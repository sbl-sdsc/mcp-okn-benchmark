"""Every number the server-version comparison's SUMMARY.md carries, recomputed from the runs.

    uv run python results-opus-v010-v030/build_stats.py

Nothing here re-runs an agent or touches an endpoint: it reads the recorded
``conditions/*.json``, ``summary.csv`` and per-attempt ``agent.json`` that the
harness already wrote, and prints them as the markdown tables the summary quotes.

Three runs per corpus, one model family. The middle one is what makes the
comparison readable: ``--model opus`` resolved to ``claude-opus-5`` for the
v0.1.0 runs and to ``claude-opus-5-5`` by the time v0.3.0 was run, so v0.3.0 was
run a second time with the model pinned. Server against server is the first
pair; model against model is the second.
"""

from __future__ import annotations

import csv
import json
import statistics
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

#: (column label, runs-root pattern). ``{c}`` is the corpus.
RUNS = (
    ("v0.1.0 · Opus 5", "runs-opus-{c}_2"),
    ("v0.3.0 · Opus 5", "runs-opus5-{c}_v030"),
    ("v0.3.0 · Opus 5.5", "runs-opus-{c}_v030"),
)

ARM_NAMED = "mcp-okn-all-tools__kg-named"
ARM_HIDDEN = "mcp-okn-all-tools__kg-not-named"
ARM_ABLATED = "mcp-okn-all-tools__kg-named__no-20-tools-a5907a"

#: (label, corpus, condition), in the order the summary reads them.
STUDIES = (
    ("single", "single", ARM_NAMED),
    ("cross, KG named", "cross", ARM_NAMED),
    ("cross, KG not named", "cross", ARM_HIDDEN),
    ("cross, 20 tools withheld", "cross", ARM_ABLATED),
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
)


def root_of(pattern: str, corpus: str) -> Path:
    """The runs root for one run of one corpus."""
    return ROOT / pattern.format(c=corpus)


def cond(pattern: str, corpus: str, arm: str) -> dict[str, Any]:
    """One condition record, as the harness wrote it."""
    path = root_of(pattern, corpus) / "conditions" / f"{arm}.json"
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
                errored += int(m.get("queries_errored") or 0)
                server += float(m.get("server_time_s") or 0.0)
                walls.append(float((a.get("timing") or {}).get("wall_s") or 0.0))
                f1s.append(float(a.get("f1") or 0.0))
                cost += cost_of(root, qid, arm, i) or 0.0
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
            "errored",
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
            cost = sum(cost_of(root, qid, arm, i) or 0.0 for qid, i, _ in att)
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
            notes = notes_of(root, arm)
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
    tool_use()
    per_record()
    misses()


if __name__ == "__main__":
    main()
