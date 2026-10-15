"""Every number the ontology rerun's SUMMARY.md carries, recomputed from the runs.

    uv run python results-ontology_2/build_stats.py

Nothing here re-runs an agent or touches an endpoint: it reads the recorded
``conditions/*.json`` and the per-attempt ``agent.json`` that the harness already
wrote. Printing them in one place is what lets the prose be checked against the
episodes rather than trusted.

This corpus has ONE condition per model, so unlike the cross-graph study there is
no arm axis. What replaces it is the corpus's own split: each of the six
questions ships with an ``-exact`` twin that keys to the un-expanded answer, so
the interesting cut is ``-expand`` against ``-exact`` rather than equipped
against ablated.
"""

from __future__ import annotations

import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MODELS = (("Opus 5", "opus"), ("Sonnet 5", "sonnet"), ("Haiku 4.5", "haiku"))

#: The single condition every root holds.
ARM = "mcp-okn-all-tools__kg-named"

#: The corpus's controls, by the filename stem the harness records. A wrong
#: answer that reproduces one is a named strategy rather than an unexplained
#: miss, which is the whole reason `run --controls` is worth passing.
CONTROLS = {
    "A-root-term-only": "stopped at the root term",
    "B-keyword-matching": "matched the category word",
}


def cond(slug: str) -> dict:
    """One condition record, as the harness wrote it."""
    path = ROOT / f"runs-{slug}-ontology_2" / "conditions" / f"{ARM}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def episodes(d: dict):
    """Every attempt in a condition, with the question id it belongs to."""
    for q in d["questions"]:
        for i, a in enumerate(q.get("attempts") or []):
            yield str(q["id"]), i + 1, a


def cost_of(slug: str, qid: str, i: int) -> float | None:
    """What one attempt cost, or None when it never reported."""
    p = (
        ROOT
        / f"runs-{slug}-ontology_2"
        / f"{qid}_results"
        / ARM
        / f"attempt-{i}"
        / "agent.json"
    )
    try:
        v = json.loads(p.read_text(encoding="utf-8")).get("total_cost_usd")
    except (OSError, ValueError):
        return None
    return float(v) if isinstance(v, int | float) and v > 0 else None


def is_control(qid: str) -> bool:
    """Whether a record is an ``-exact`` twin rather than the real question."""
    return "-exact_" in qid


def control_name(attempt: dict) -> str | None:
    """The control a wrong answer reproduced, by stem, or None."""
    c = (attempt.get("comparison") or {}).get("control")
    return str(c).split("/")[-1] if c else None


def _row(label: str, cells: list[str]) -> str:
    return f"| {label} | {' | '.join(cells)} |"


def table(title: str, head: list[str], rows: list[str]) -> None:
    """Print one markdown table under its heading."""
    print(f"\n### {title}\n")
    print(f"| Model | {' | '.join(head)} |")
    print("|---|" + "---:|" * len(head))
    for r in rows:
        print(r)


def main() -> None:
    """Print every table and figure the summary quotes."""
    conds = {slug: cond(slug) for _, slug in MODELS}

    # --- headline -----------------------------------------------------------
    rows = []
    for name, slug in MODELS:
        s = conds[slug]["summary"]
        rows.append(
            _row(
                name,
                [
                    f"{s['exact']}/12",
                    f"{s['exact_rate'] * 100:.0f}%",
                    f"{s['mean_f1']:.2f}",
                    f"{s['ever_exact']}/12",
                    str(s["flaky"]),
                ],
            )
        )
    table(
        "Outcome",
        ["always exact", "mean rate", "mean F1", "ever exact", "flaky"],
        rows,
    )

    # --- the corpus's own split --------------------------------------------
    rows = []
    for name, slug in MODELS:
        qs = conds[slug]["questions"]
        exact = [q for q in qs if is_control(str(q["id"]))]
        expand = [q for q in qs if not is_control(str(q["id"]))]
        ok = lambda g: sum(1 for q in g if q["exact_count"] == q["runs"])  # noqa: E731
        rows.append(
            _row(name, [f"{ok(expand)}/{len(expand)}", f"{ok(exact)}/{len(exact)}"])
        )
    table("Always exact, by record kind", ["-expand", "-exact"], rows)

    # --- what the wrong answers were ---------------------------------------
    rows = []
    for name, slug in MODELS:
        hits = Counter()
        wrong = 0
        for _qid, _i, a in episodes(conds[slug]):
            if a.get("exact"):
                continue
            wrong += 1
            n = control_name(a)
            if n:
                hits[n] += 1
        cells = [str(hits.get(k, 0)) for k in CONTROLS]
        cells.append(str(wrong - sum(hits.values())))
        cells.append(str(wrong))
        rows.append(_row(name, cells))
    table(
        "Wrong episodes, by named strategy",
        [f"{k} ({v})" for k, v in CONTROLS.items()] + ["unmatched", "wrong"],
        rows,
    )

    # --- effort -------------------------------------------------------------
    rows = []
    for name, slug in MODELS:
        d = conds[slug]
        tc = d["summary"]["tool_calls"]
        n = d["summary"]["n"]
        server = [a["metrics"].get("server_time_s") or 0.0 for _q, _i, a in episodes(d)]
        costs = [c for c in (cost_of(slug, q, i) for q, i, _a in episodes(d)) if c]
        rows.append(
            _row(
                name,
                [
                    f"{tc.get('sparql_query', 0) / n:.1f}",
                    f"{tc.get('expand_ontology_term', 0) / n:.2f}",
                    f"{sum(server):.0f}s",
                    f"{statistics.median(server):.1f}s",
                    f"${sum(costs):.2f}",
                ],
            )
        )
    table(
        "Effort",
        [
            "SPARQL/record",
            "expand_ontology_term/record",
            "server total",
            "server median",
            "cost total",
        ],
        rows,
    )

    # --- per record, across models -----------------------------------------
    ids = sorted({str(q["id"]) for q in conds["opus"]["questions"]})
    print("\n### Per record\n")
    print("| Record | " + " | ".join(n for n, _ in MODELS) + " |")
    print("|---|" + "---:|" * len(MODELS))
    for qid in ids:
        cells = []
        for _n, slug in MODELS:
            q = next(q for q in conds[slug]["questions"] if str(q["id"]) == qid)
            mark = ""
            for _qq, _i, a in episodes(conds[slug]):
                if _qq == qid and (n := control_name(a)):
                    mark = f" ({CONTROLS.get(n, n)})"
                    break
            cells.append(f"{q['exact_count']}/{q['runs']}{mark}")
        print(f"| `{qid}` | " + " | ".join(cells) + " |")
    print(
        "\nA parenthesised note is the control that model's wrong answers reproduced."
    )


if __name__ == "__main__":
    main()
