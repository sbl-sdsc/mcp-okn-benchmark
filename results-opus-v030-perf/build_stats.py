"""Every number the v0.3.0-against-perf SUMMARY.md carries, recomputed from the runs.

    uv run python results-opus-v030-perf/build_stats.py

Nothing here re-runs an agent or touches an endpoint: it reads the recorded
``conditions/*.json``, ``summary.csv`` and per-attempt ``agent.json`` /
``calls.json`` that the harness already wrote, and prints them as the markdown
tables the summary quotes.

Five runs per corpus, one model (``claude-opus-5-5``, effort high): mcp-okn
v0.3.0, then two rounds of the ``perf/benchmark-efficiency`` branch and the
``perf/round-3`` and ``perf/round-4`` branches. Each perf
root carries the exact build it ran as ``mcp-okn-base-commit*.txt`` plus
``mcp-okn-perf*.patch``.
"""

from __future__ import annotations

import csv
import json
import re
import statistics
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

#: (column label, runs-root pattern). ``{c}`` is the corpus.
RUNS = (
    ("v0.3.0", "runs-opus-{c}_v030"),
    ("perf round 1", "runs-opus-{c}_perf"),
    ("perf round 2", "runs-opus-{c}_perf2"),
    ("perf round 3", "runs-opus-{c}_perf3"),
    ("perf round 4", "runs-opus-{c}_perf4"),
)

ARM_NAMED = "mcp-okn-all-tools__kg-named"
ARM_HIDDEN = "mcp-okn-all-tools__kg-not-named"
#: The withheld arm's directory carries the count and a hash of the withheld
#: tools, which differ between builds (v0.3.0 withholds 20 of 23, perf 22 of 24:
#: both leave sparql_query and expand_ontology_term; v0.3.0 also left
#: get_valid_contrasts). Resolved per root by :func:`arm_dir`.
ARM_ABLATED = "WITHHELD"

#: (label, corpus, condition), in the order the summary reads them.
STUDIES = (
    ("single", "single", ARM_NAMED),
    ("cross, KG named", "cross", ARM_NAMED),
    ("cross, KG not named", "cross", ARM_HIDDEN),
    ("cross, tools withheld", "cross", ARM_ABLATED),
    ("ontology", "ontology", ARM_NAMED),
)

#: The server tools whose use is worth counting per attempt. ``sparql_query``
#: is reported separately as queries run; ``submit_csv`` is the harness's own.
TOOLS = (
    "get_schema",
    "list_kgs",
    "describe_kg",
    "get_join_strategy",
    "probe_namespaces",
    "find_crosswalks",
    "find_context_sources",
    "get_valid_contrasts",
    "expand_ontology_term",
    "lookup_term",
)


def root_of(pattern: str, corpus: str) -> Path:
    """The runs root for one run of one corpus."""
    return ROOT / pattern.format(c=corpus)


def arm_dir(pattern: str, corpus: str, arm: str) -> str:
    """The condition directory for an arm in one root."""
    if arm != ARM_ABLATED:
        return arm
    hits = sorted(
        (root_of(pattern, corpus) / "conditions").glob(
            "mcp-okn-all-tools__kg-named__no-*.json"
        )
    )
    return hits[0].stem


def cond(pattern: str, corpus: str, arm: str) -> dict[str, Any]:
    """One condition record, as the harness wrote it."""
    path = (
        root_of(pattern, corpus)
        / "conditions"
        / f"{arm_dir(pattern, corpus, arm)}.json"
    )
    return json.loads(path.read_text(encoding="utf-8"))


def short(qid: str, corpus: str) -> str:
    """A record id without the corpus suffix every id in it shares."""
    return qid.removesuffix(f"_{corpus}")


def attempts(d: dict[str, Any]):
    """Every attempt in a condition, with its record id and 1-based index."""
    for q in d["questions"]:
        for i, a in enumerate(q.get("attempts") or []):
            yield str(q["id"]), i + 1, a


def cost_of(root: Path, qid: str, arm: str, i: int) -> float | None:
    """What one attempt cost, or None when it never reported."""
    p = root / f"{qid}_results" / arm / f"attempt-{i}" / "agent.json"
    try:
        v = json.loads(p.read_text(encoding="utf-8")).get("total_cost_usd")
    except (OSError, ValueError):
        return None
    return float(v) if isinstance(v, int | float) and v > 0 else None


def notes_of(root: Path, arm: str) -> dict[tuple[str, int], str]:
    """The scorer's one-line note per attempt, from ``summary.csv``."""
    with (root / "summary.csv").open(encoding="utf-8") as f:
        return {
            (r["question"], int(r["attempt"])): r["notes"]
            for r in csv.DictReader(f)
            if r["condition"] == arm
        }


def queries(a: dict[str, Any]) -> int:
    """Queries one attempt ran."""
    return int((a.get("metrics") or {}).get("queries_run") or 0)


def table(title: str, head: list[str], rows: list[list[str]]) -> None:
    """Print one markdown table under its heading, first column left-aligned."""
    print(f"\n### {title}\n")
    print("| " + " | ".join(head) + " |")
    print("|---|" + "---:|" * (len(head) - 1))
    for r in rows:
        print("| " + " | ".join(r) + " |")


def headline() -> None:
    """Exact attempts and queries per study and arm, one row each."""
    rows = []
    for label, corpus, arm in STUDIES:
        cells = [label]
        for _, pattern in RUNS:
            d = cond(pattern, corpus, arm)
            att = list(attempts(d))
            exact = sum(1 for *_, a in att if a.get("exact"))
            cells.append(f"{exact}/{len(att)}")
        for _, pattern in RUNS:
            d = cond(pattern, corpus, arm)
            att = list(attempts(d))
            cells.append(f"{sum(queries(a) for *_, a in att) / len(att):.1f}")
        rows.append(cells)
    names = [n for n, _ in RUNS]
    table(
        "Exact attempts, and queries per attempt",
        ["Study / arm", *names, *(f"q/att {n}" for n in names)],
        rows,
    )


def totals() -> None:
    """Every measured quantity per run, summed across all five study arms."""
    rows = []
    for name, pattern in RUNS:
        n = exact = always = records = q = errored = 0
        server = cost = 0.0
        walls: list[float] = []
        f1s: list[float] = []
        for _, corpus, arm in STUDIES:
            d = cond(pattern, corpus, arm)
            root = root_of(pattern, corpus)
            for qq in d["questions"]:
                records += 1
                always += qq["exact_count"] == qq["runs"]
            for qid, i, a in attempts(d):
                m = a.get("metrics") or {}
                n += 1
                exact += bool(a.get("exact"))
                q += queries(a)
                server += float(m.get("server_time_s") or 0.0)
                walls.append(float((a.get("timing") or {}).get("wall_s") or 0.0))
                f1s.append(float(a.get("f1") or 0.0))
                cost += cost_of(root, qid, arm_dir(pattern, corpus, arm), i) or 0.0
        # The harness's queries_errored counts MCP-level errors only, and the perf
        # builds return a failed query as an ordinary reply with an "error" key;
        # count failures from the calls themselves so every run is measured alike.
        errored = sum(
            1
            for _, corpus, arm in STUDIES
            for _, calls in episode_files(pattern, corpus, arm)
            for c in calls
            if c.get("name") == "sparql_query"
            and outcome_of(c) not in ("rows", "zero rows")
        )
        rows.append(
            [
                name,
                f"{exact}/{n}",
                f"{always}/{records}",
                f"{statistics.mean(f1s):.3f}",
                str(q),
                f"{q / n:.1f}",
                str(errored),
                f"{server:.0f}s",
                f"{statistics.median(walls):.0f}s",
                f"${cost:.2f}",
            ]
        )
    table(
        "All five study arms together",
        [
            "Run",
            "exact attempts",
            "always-exact records",
            "mean F1",
            "queries",
            "q/att",
            "failed",
            "server total",
            "wall median",
            "cost",
        ],
        rows,
    )


def per_arm_effort() -> None:
    """Server time and cost per study arm, so a delta can be placed."""
    rows = []
    for label, corpus, arm in STUDIES:
        cells = [label]
        for _, pattern in RUNS:
            d = cond(pattern, corpus, arm)
            root = root_of(pattern, corpus)
            att = list(attempts(d))
            server = sum(
                float((a.get("metrics") or {}).get("server_time_s") or 0.0)
                for *_, a in att
            )
            dirname = arm_dir(pattern, corpus, arm)
            cost = sum(cost_of(root, qid, dirname, i) or 0.0 for qid, i, _ in att)
            wall = statistics.median(
                float((a.get("timing") or {}).get("wall_s") or 0.0) for *_, a in att
            )
            cells.append(f"{server:.0f}s · {wall:.0f}s · ${cost:.2f}")
        rows.append(cells)
    table(
        "Server total · wall median · cost, per arm",
        ["Study / arm", *(n for n, _ in RUNS)],
        rows,
    )


def tool_use() -> None:
    """How often each server tool was called, per attempt, per arm.

    The withheld arm is left out: with twenty tools removed there is nothing to
    count but the three that remain.
    """
    for label, corpus, arm in STUDIES:
        if arm == ARM_ABLATED:
            continue
        rows = []
        for name, pattern in RUNS:
            att = list(attempts(cond(pattern, corpus, arm)))
            calls = [(a.get("metrics") or {}).get("tool_calls") or {} for *_, a in att]
            rows.append(
                [name]
                + [
                    f"{sum(c.get(t, 0) for c in calls) / len(att):.2f}"
                    for t in ("sparql_query", *TOOLS)
                ]
            )
        table(
            f"Tool calls per attempt — {label}", ["Run", "sparql_query", *TOOLS], rows
        )


# ── tokens, replies and query outcomes (from agent.json / calls.json) ────────


def episode_files(pattern: str, corpus: str, arm: str):
    """(agent.json dict, calls list) for every attempt of one arm in one run."""
    root = root_of(pattern, corpus)
    dirname = arm_dir(pattern, corpus, arm)
    for qid, i, _ in attempts(cond(pattern, corpus, arm)):
        base = root / f"{qid}_results" / dirname / f"attempt-{i}"
        try:
            agent = json.loads((base / "agent.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            agent = {}
        try:
            calls = json.loads((base / "calls.json").read_text(encoding="utf-8"))
            calls = calls.get("calls") or []
        except (OSError, ValueError):
            calls = []
        yield agent, calls


def tokens() -> None:
    """Token use per attempt: what the cost is made of.

    With a one-hour cache, an attempt pays 2× for every token written to the
    cache (each tool reply, once) and 0.1× for every token read back from it
    (the whole conversation, again on every turn).
    """
    rows = []
    for label, corpus, arm in (*STUDIES, ("**all five**", None, None)):
        cells = [label]
        for _, pattern in RUNS:
            eps = [
                e
                for _, c, a in (STUDIES if corpus is None else [(label, corpus, arm)])
                for e in episode_files(pattern, c, a)
            ]
            n = len(eps)
            u = [(e[0].get("usage") or {}) for e in eps]
            cw = sum(x.get("cache_creation_input_tokens", 0) for x in u) / n
            cr = sum(x.get("cache_read_input_tokens", 0) for x in u) / n
            out = sum(x.get("output_tokens", 0) for x in u) / n
            turns = sum(int(e[0].get("num_turns") or 0) for e in eps) / n
            cells.append(
                f"{cw / 1000:.1f}K · {cr / 1000:.0f}K · {out / 1000:.1f}K · {turns:.1f}"
            )
        rows.append(cells)
    table(
        "Cache writes · cache reads · output tokens · turns, per attempt",
        ["Study / arm", *(n for n, _ in RUNS)],
        rows,
    )


def reply_chars() -> None:
    """Characters each server tool returned, per attempt, all five arms.

    Read from ``calls.json``, which caps a logged reply at 32,000 characters,
    so a run with more oversized replies is understated more.
    """
    per: dict[str, dict[str, int]] = {}
    count: dict[str, int] = {}
    largest: dict[str, int] = {}
    for name, pattern in RUNS:
        per[name] = {}
        count[name] = 0
        largest[name] = 0
        for _, corpus, arm in STUDIES:
            for _, calls in episode_files(pattern, corpus, arm):
                count[name] += 1
                for c in calls:
                    if c.get("name") == "submit_csv":
                        continue
                    n = len(c.get("result") or "")
                    per[name][c["name"]] = per[name].get(c["name"], 0) + n
                    largest[name] = max(largest[name], n)
    tools = sorted(
        {t for d in per.values() for t in d}, key=lambda t: -per[RUNS[0][0]].get(t, 0)
    )
    rows = []
    for t in tools:
        vals = [per[n].get(t, 0) / count[n] for n, _ in RUNS]
        if max(vals) < 50:
            continue
        rows.append([f"`{t}`", *(f"{v / 1000:.1f}K" for v in vals)])
    rows.append(
        [
            "**all tools**",
            *(f"**{sum(per[n].values()) / count[n] / 1000:.1f}K**" for n, _ in RUNS),
        ]
    )
    table(
        "Reply characters per attempt, by tool (all five arms)",
        ["Tool", *(n for n, _ in RUNS)],
        rows,
    )


def outcome_of(c: dict[str, Any]) -> str:
    """What one sparql_query call came to."""
    if c.get("row_count") is not None:
        return "zero rows" if c["row_count"] == 0 else "rows"
    text = ((c.get("result") or "") + (c.get("error") or "")).lower()
    # A reply's `prefixes_added` list names prefixes mcp-okn declared, not a
    # failure; left in, any HTTP 400 beside it would read as an undeclared prefix.
    text = re.sub(r'"prefixes_added":\[[^\]]*\]', "", text)
    if "not run:" in text:
        return "refused before running"
    if "stopped after 15s" in text:
        return "stopped at the 15 s scan limit"
    if "allocate" in text:
        return "out of memory"
    if "timed out" in text or "timeout" in text:
        return "timed out"
    if "was not registered" in text or ("prefix" in text and "400" in text):
        return "undeclared prefix"
    if any(k in text for k in ("502", "503", "504", "429", "gateway")):
        return "gateway / rate limit"
    if '"text"' in text or '"format"' in text:
        return "rows"  # csv / tsv replies carry no row count
    return "other endpoint error"


OUTCOMES = (
    "rows",
    "zero rows",
    "refused before running",
    "stopped at the 15 s scan limit",
    "out of memory",
    "timed out",
    "undeclared prefix",
    "gateway / rate limit",
    "other endpoint error",
)


def query_outcomes() -> None:
    """Every sparql_query call, by what it came to, plus the reply sidecars."""
    tallies = {}
    for name, pattern in RUNS:
        t = dict.fromkeys(OUTCOMES, 0)
        side = {"diagnosis": 0, "prefixes_added": 0, "warnings": 0, "truncated": 0}
        secs = dict.fromkeys(OUTCOMES, 0.0)
        for _, corpus, arm in STUDIES:
            for _, calls in episode_files(pattern, corpus, arm):
                for c in calls:
                    if c.get("name") != "sparql_query":
                        continue
                    o = outcome_of(c)
                    t[o] += 1
                    secs[o] += float(c.get("duration_s") or 0.0)
                    r = c.get("result") or ""
                    for k in side:
                        if f'"{k}"' in r:
                            side[k] += 1
        tallies[name] = (t, side, secs)
    rows = []
    for o in OUTCOMES:
        rows.append(
            [o, *(f"{tallies[n][0][o]} · {tallies[n][2][o]:.0f}s" for n, _ in RUNS)]
        )
    rows.append(
        [
            "**all queries**",
            *(
                f"**{sum(tallies[n][0].values())} · {sum(tallies[n][2].values()):.0f}s**"
                for n, _ in RUNS
            ),
        ]
    )
    table(
        "sparql_query calls by outcome · seconds spent on them (all five arms)",
        ["Outcome", *(n for n, _ in RUNS)],
        rows,
    )
    rows = [
        [f"`{k}`", *(str(tallies[n][1][k]) for n, _ in RUNS)]
        for k in ("diagnosis", "prefixes_added", "warnings", "truncated")
    ]
    table(
        "Replies carrying each sidecar field (all five arms)",
        ["Field", *(n for n, _ in RUNS)],
        rows,
    )


def per_record() -> None:
    """Exact attempts and queries per attempt, per record, for every arm."""
    for label, corpus, arm in STUDIES:
        conds = [cond(p, corpus, arm) for _, p in RUNS]
        ids = sorted({str(q["id"]) for d in conds for q in d["questions"]})
        rows = []
        for qid in ids:
            ex, qs = [], []
            for d in conds:
                q = next((q for q in d["questions"] if str(q["id"]) == qid), None)
                if q is None:
                    ex.append("—")
                    qs.append("—")
                    continue
                n = [queries(a) for a in q["attempts"]]
                ex.append(f"{q['exact_count']}/{q['runs']}")
                qs.append("·".join(map(str, n)) + f" = {sum(n)}")
            rows.append([f"`{short(qid, corpus)}`", *ex, *qs])
        names = [n for n, _ in RUNS]
        table(
            f"Per record — {label}",
            ["Record", *names, *(f"queries {n}" for n in names)],
            rows,
        )


def misses() -> None:
    """Every attempt that was not exact, with the scorer's reason."""
    rows = []
    for label, corpus, arm in STUDIES:
        for name, pattern in RUNS:
            root = root_of(pattern, corpus)
            notes = notes_of(root, arm_dir(pattern, corpus, arm))
            for qid, i, a in attempts(cond(pattern, corpus, arm)):
                if a.get("exact"):
                    continue
                note = notes.get((qid, i), "").replace("|", "/")
                rows.append(
                    [
                        label,
                        name,
                        f"`{short(qid, corpus)}` #{i}",
                        f"{float(a.get('f1') or 0):.2f}",
                        note[:120] + ("…" if len(note) > 120 else ""),
                    ]
                )
    table("Every miss", ["Study / arm", "Run", "Record", "F1", "Scorer's note"], rows)


def main() -> None:
    """Print every table the summary quotes."""
    headline()
    totals()
    per_arm_effort()
    tokens()
    reply_chars()
    query_outcomes()
    tool_use()
    per_record()
    misses()


if __name__ == "__main__":
    main()
