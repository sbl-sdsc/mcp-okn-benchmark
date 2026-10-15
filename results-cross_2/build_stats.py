"""Every number the three-model SUMMARY.md carries, recomputed from the runs.

    uv run python results-cross_2/build_stats.py

Nothing here re-runs an agent or touches an endpoint: it reads the recorded
``conditions/*.json`` and the per-attempt ``agent.json`` that the harness already
wrote. Printing them in one place is what lets the prose be checked against the
episodes rather than trusted.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MODELS = (("Opus 5", "opus"), ("Sonnet 5", "sonnet"), ("Haiku 4.5", "haiku"))
ARMS = (
    ("equipped", "mcp-okn-all-tools__kg-named"),
    ("KG not named", "mcp-okn-all-tools__kg-not-named"),
    ("ablated", "mcp-okn-all-tools__kg-named__no-20-tools-a5907a"),
)


def cond(slug: str, arm: str) -> dict:
    """One condition record, as the harness wrote it."""
    path = ROOT / f"runs-{slug}-cross_2" / "conditions" / f"{arm}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def episodes(d: dict):
    """Every attempt in a condition, with the question id it belongs to."""
    for q in d["questions"]:
        for i, a in enumerate(q.get("attempts") or []):
            yield str(q["id"]), i + 1, a


def cost_of(slug: str, arm: str, qid: str, i: int) -> float | None:
    """What one attempt cost, or None when it never reported."""
    p = (
        ROOT
        / f"runs-{slug}-cross_2"
        / f"{qid}_results"
        / arm
        / f"attempt-{i}"
        / "agent.json"
    )
    try:
        v = json.loads(p.read_text(encoding="utf-8")).get("total_cost_usd")
    except (OSError, ValueError):
        return None
    return float(v) if isinstance(v, int | float) and v > 0 else None


def grid(title: str, cell, fmt="{}") -> None:
    """One model x arm table, in the layout SUMMARY.md uses."""
    print(f"\n### {title}\n")
    print("| | equipped | KG not named | ablated |")
    print("|---|:---:|:---:|:---:|")
    for name, slug in MODELS:
        cells = []
        for _, arm in ARMS:
            try:
                cells.append(fmt.format(cell(slug, arm)))
            except (OSError, ValueError, KeyError):
                cells.append("—")
        print(f"| **{name}** | {' | '.join(cells)} |")


def main() -> None:
    """Print every table the SUMMARY carries, recomputed from disk."""
    print("# Recomputed statistics — results-cross_2\n")

    # --- validity: every cell complete, nothing blocked ---------------------
    print("## Cell validity (episodes reaching the tools and submitting)\n")
    print("| Model | Arm | episodes | submitted | blocked |")
    print("|---|---|---:|---:|---:|")
    for name, slug in MODELS:
        for label, arm in ARMS:
            try:
                d = cond(slug, arm)
            except OSError:
                print(f"| {name} | {label} | MISSING | | |")
                continue
            eps = list(episodes(d))
            blocked = sum(1 for _, _, a in eps if a.get("blocked"))
            print(
                f"| {name} | {label} | {len(eps)} | "
                f"{d['summary'].get('submitted')}/12 | {blocked} |"
            )

    grid("Records always exact (of 12)", lambda s, a: cond(s, a)["summary"]["exact"])
    grid("Records ever exact (of 12)", lambda s, a: cond(s, a)["summary"]["ever_exact"])
    grid("Flaky records", lambda s, a: cond(s, a)["summary"]["flaky"])
    grid("Mean F1", lambda s, a: cond(s, a)["summary"]["mean_f1"], "{:.4f}")
    grid(
        "Queries per episode (mean)",
        lambda s, a: cond(s, a)["summary"]["queries_run"] / 12,
        "{:.1f}",
    )

    def median_server(slug: str, arm: str) -> float:
        vals = [
            a["timing"]["server_s"]
            for _, _, a in episodes(cond(slug, arm))
            if (a.get("timing") or {}).get("server_s") is not None
        ]
        return statistics.median(vals)

    grid("Median server seconds per episode", median_server, "{:.1f}s")

    def total_server(slug: str, arm: str) -> float:
        return sum(
            a["timing"]["server_s"]
            for _, _, a in episodes(cond(slug, arm))
            if (a.get("timing") or {}).get("server_s") is not None
        )

    grid("Total server seconds", total_server, "{:.0f}s")

    def total_cost(slug: str, arm: str) -> float:
        return sum(
            c
            for qid, i, _ in episodes(cond(slug, arm))
            if (c := cost_of(slug, arm, qid, i)) is not None
        )

    grid("Total cost", total_cost, "${:.2f}")

    def _safe(fn, slug, arm, default=0.0):
        """A cell's value, or a default while its arm is still running."""
        try:
            return fn(slug, arm)
        except (OSError, ValueError, KeyError, statistics.StatisticsError):
            return default

    grand = sum(_safe(total_cost, s, a) for _, s in MODELS for _, a in ARMS)
    missing = [
        f"{n}/{lbl}"
        for n, s in MODELS
        for lbl, a in ARMS
        if not (ROOT / f"runs-{s}-cross_2" / "conditions" / f"{a}.json").exists()
    ]
    note = f"  (incomplete — missing {', '.join(missing)})" if missing else ""
    print(f"\n**Grand total cost: ${grand:.2f}**{note}")

    # --- ablation ratio ----------------------------------------------------
    print("\n### Ablated / equipped, median server time\n")
    print("| Model | ratio |")
    print("|---|---:|")
    for name, slug in MODELS:
        try:
            e = median_server(slug, ARMS[0][1])
            b = median_server(slug, ARMS[2][1])
        except (OSError, statistics.StatisticsError):
            print(f"| **{name}** | — |")
            continue
        print(f"| **{name}** | {b / e:.1f}× |")

    # --- per-record exact counts ------------------------------------------
    print("\n## Per-record exact counts (of 3 attempts)\n")
    ids = [str(q["id"]) for q in cond("opus", ARMS[0][1])["questions"]]
    head = " | ".join(f"{n} {lbl}" for n, _ in MODELS for lbl, _ in ARMS)
    print(f"| Question | {head} |")
    print("|---" + "|:---:" * (len(MODELS) * len(ARMS)) + "|")
    for qid in ids:
        cells = []
        for _, slug in MODELS:
            for _, arm in ARMS:
                try:
                    d = cond(slug, arm)
                    q = next(q for q in d["questions"] if str(q["id"]) == qid)
                    cells.append(f"{q['exact_count']}/{len(q['attempts'])}")
                except (OSError, StopIteration, KeyError):
                    cells.append("—")
        print(f"| `{qid.replace('_cross', '')}` | {' | '.join(cells)} |")

    # --- tool spine and leak guard ----------------------------------------
    print("\n## Tool calls per arm (mean per episode) and leak guard\n")
    for name, slug in MODELS:
        for label, arm in ARMS:
            try:
                s = cond(slug, arm)["summary"]
            except OSError:
                continue
            leaks = s.get("leaks_blocked") or {}
            tools = ", ".join(
                f"{k} {v}" for k, v in sorted(s.get("tool_calls", {}).items())
            )
            print(f"- **{name} · {label}** — {tools}")
            if leaks:
                print(f"  - leak guard redacted: {sum(leaks.values())} replies {leaks}")


if __name__ == "__main__":
    main()
