"""Build the figures comparing mcp-okn v0.3.0 through v0.6.3, Opus 5.5 only.

    uv run python results-opus-v030-v063/build_comparison.py

The model is held fixed (``claude-opus-5-5``, effort high) and six mcp-okn
releases are stacked as bands:

``v0.3.0``
    ``runs-opus-{single,cross,ontology}_v030/``, the baseline.
``v0.4.0``
    ``runs-opus-*_v040/``: compact replies, reply budgets, timeouts, the 15 s
    scan stop, ``lookup_term``, zero-row diagnosis, refusing certain-to-fail
    queries, standard and KG prefixes, gateway retries.
``v0.5.0``
    ``runs-opus-*_v050/``: shorter tool descriptions, schemas fetched in one
    turn, ASK results, leaner replies.
``v0.6.0``
    ``runs-opus-*_v060/``: core tools loaded upfront in Claude Code,
    ``query_template`` written in the reply's prefixes.
``v0.6.2``
    ``runs-opus-*_v062/``: 52 faster crosswalk join skeletons and the opt-in
    ``# okn:prefilter`` namespace prefilter.
``v0.6.3``
    ``runs-opus-*_v063/``: VALUES lists that feed an open predicate written
    inline as a UNION, ``lookup_term``'s VALUES moved into each branch, an rdkg
    usage note and the rdkg-to-GXA gene crosswalk.

Sixteen figures are built. One overview, ``overview.svg``, puts every study arm
on one page as exact attempts and queries per attempt. The other fifteen are
the per-attempt grids the sibling studies use, five per corpus —
``{outcome,f1,queries,server-time,cost}-{single,cross,ontology}.svg`` — with the
six releases as bands where those studies have three models.

Visual language is imported from :mod:`okn_benchmark.figure` rather than
re-chosen, so these sit beside the three-model figures without the reader having
to relearn anything.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from okn_benchmark.figure import (
    _OUTCOME_FILL,
    AXIS,
    F1_BANDS,
    F1_FILL,
    GRID,
    INK,
    MUTED,
    PALETTE,
    RAMP,
    SECONDARY,
    SURFACE,
    _deadlines,
    _domain,
    _grid,
    _heat,
    _median,
    _outcome,
    _queries,
    _ramp_legend,
    _server_s,
    _swatch_legend,
    deadline_label,
    f1_band,
    is_timeout,
    outcome_labels,
)
from okn_benchmark.report import _display_key, load_conditions

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent

#: (band label, runs-root pattern). The band's second line is the model ID the
#: run resolved to, because the short name is exactly what changed under
#: ``--model opus`` between the two sweeps.
RUNS = (
    ("mcp-okn v0.3.0\nclaude-opus-5-5", "runs-opus-{c}_v030"),
    ("mcp-okn v0.4.0\nclaude-opus-5-5", "runs-opus-{c}_v040"),
    ("mcp-okn v0.5.0\nclaude-opus-5-5", "runs-opus-{c}_v050"),
    ("mcp-okn v0.6.0\nclaude-opus-5-5", "runs-opus-{c}_v060"),
    ("mcp-okn v0.6.2\nclaude-opus-5-5", "runs-opus-{c}_v062"),
    ("mcp-okn v0.6.3\nclaude-opus-5-5", "runs-opus-{c}_v063"),
)

CORPORA = (
    ("single", "Single Graph Corpus"),
    ("cross", "Cross Graph Corpus"),
    ("ontology", "Ontology Corpus"),
)


def root_of(pattern: str, corpus: str) -> Path:
    """The runs root for one run of one corpus."""
    return ROOT / pattern.format(c=corpus)


def cells(root: Path) -> list[dict[str, Any]]:
    """A root's conditions, in the order every table and legend shows them."""
    return sorted(load_conditions(root), key=lambda c: _display_key(c.get("meta", {})))


def arm_label(meta: dict[str, Any]) -> str:
    """The condition, without the run that bands it."""
    hint = "KG named" if meta.get("kg_hint") == "tags" else "KG not named"
    withheld = meta.get("disabled_tools") or []
    return hint + (f", −{len(withheld)} tools" if withheld else "")


def paired_order(qid: str) -> tuple[str, int, str]:
    """Ontology columns: each question immediately followed by its ``-exact`` twin.

    Alphabetically the twin sorts first and the six pairs scatter; this is the
    same key ``results-ontology_2/build_comparison.py`` uses.
    """
    return (qid.rsplit("_", 1)[-1], 1 if "-exact_" in qid else 0, qid)


def cost_of(root: Path, qid: str, arm: str, index: int) -> float | None:
    """What one attempt cost, or ``None`` when it stalled before reporting."""
    path = root / f"{qid}_results" / arm / f"attempt-{index}" / "agent.json"
    try:
        value = json.loads(path.read_text(encoding="utf-8")).get("total_cost_usd")
    except (OSError, ValueError):
        return None
    return float(value) if isinstance(value, int | float) and value > 0 else None


def each_cell(corpus: str):
    """Every (band, root, condition) on a corpus's figures, in display order."""
    for band, pattern in RUNS:
        root = root_of(pattern, corpus)
        for c in cells(root):
            yield band, root, c


def rows_for(corpus: str, cell_of: Any) -> list[tuple[tuple[str, str], dict]]:
    """One row per run per arm; ``cell_of`` gets the attempt and where it lives."""
    rows = []
    for band, root, c in each_cell(corpus):
        arm = str(c.get("_dir"))
        name = f"{band.replace(chr(10), ' · ')} · {arm_label(c['meta'])}"
        per = {
            str(q["id"]): [
                cell_of(a, str(q["id"]), name, root, arm, i + 1)
                for i, a in enumerate(q.get("attempts") or [])
            ]
            for q in c.get("questions") or []
        }
        rows.append(((band, arm_label(c["meta"])), per))
    return rows


def every_attempt(corpus: str):
    """Every attempt on a corpus's figures, with where it lives."""
    for _, root, c in each_cell(corpus):
        arm = str(c.get("_dir"))
        for q in c.get("questions") or []:
            for i, a in enumerate(q.get("attempts") or []):
                yield a, str(q["id"]), root, arm, i + 1


def per_row(corpus: str, reduce: Any) -> list[str]:
    """One total per row, in :func:`rows_for` order."""
    out = []
    for _, root, c in each_cell(corpus):
        arm = str(c.get("_dir"))
        att = [
            (a, str(q["id"]), root, arm, i + 1)
            for q in c.get("questions") or []
            for i, a in enumerate(q.get("attempts") or [])
        ]
        out.append(reduce(att))
    return out


def summed(get: Any, fmt: Any) -> Any:
    """A row reducer that sums ``get``, marking a lower bound with >=.

    A row holding an attempt killed at the timeout, or one that never reported,
    understates whatever is summed, so it says so.
    """

    def reduce(att: list[tuple]) -> str:
        total, bounded = 0.0, False
        for a, *where in att:
            v = get(a, *where)
            if v is None or is_timeout(a):
                bounded = True
            if v is not None:
                total += v
        return ("≥" if bounded else "") + fmt(total)

    return reduce


def write(svg: str | None, name: str) -> None:
    """Write one figure, refusing rather than emitting an empty one."""
    if svg is None:
        raise SystemExit(f"nothing to plot for {name}")
    (HERE / name).write_text(svg, encoding="utf-8")
    print(f"  wrote {HERE.name}/{name}")


def heat_figure(
    corpus: str,
    title: str,
    get: Any,
    *,
    what: str,
    fmt_cell: Any,
    fmt_legend: Any,
    fmt_total: Any,
    deadline: str,
    unit: str = "",
    missing: str = "not measured",
    order: Any = None,
) -> str | None:
    """One quantitative grid: a diverging ramp about the median attempt."""
    values = [
        v for a, *where in every_attempt(corpus) if (v := get(a, *where)) is not None
    ]
    lo, hi = _domain(values)
    mid = _median(values)
    shade = _heat(lo, hi, mid)

    def cell(a, qid, name, root, arm, i):
        v = get(a, qid, root, arm, i)
        if v is None:
            return (
                SURFACE,
                f' stroke="{AXIS}" stroke-width="1.2"',
                f"{name} · {qid} · {missing}",
            )
        attrs = f' stroke="{INK}" stroke-width="1.6"' if is_timeout(a) else ""
        return (shade(v), attrs, f"{name} · {qid} · {fmt_cell(v)}")

    return _grid(
        rows_for(corpus, cell),
        legend=_ramp_legend(
            lo,
            hi,
            mid,
            fmt_legend,
            deadline,
            (RAMP[-3], f' stroke="{INK}" stroke-width="1.6"'),
            unit=unit,
        ),
        totals=("total", per_row(corpus, summed(get, fmt_total))),
        title=title,
        desc=f"Heatmap of {what} per attempt, Opus 5.5 against six "
        "mcp-okn builds, three attempts per question.",
        order=order,
    )


def corpus_figures(corpus: str, corpus_title: str) -> None:
    """The five per-attempt grids for one corpus."""
    deadlines = [s for _, root, _ in each_cell(corpus) for s in _deadlines(root)]
    deadline = deadline_label(deadlines)
    states = outcome_labels(deadlines)
    order = paired_order if corpus == "ontology" else None
    n_att = sum(1 for _ in every_attempt(corpus))

    def outcome_cell(a, qid, name, root, arm, i):
        rung = _outcome(a)
        stroke = (
            f' stroke="{MUTED}" stroke-width="1.4"' if rung == len(states) - 1 else ""
        )
        return (_OUTCOME_FILL[rung], stroke, f"{name} · {qid} · {states[rung]}")

    def exact(att: list[tuple]) -> str:
        return f"{sum(1 for a, *_ in att if _outcome(a) == 0)}/{len(att)}"

    write(
        _grid(
            rows_for(corpus, outcome_cell),
            legend=lambda x0: _swatch_legend(x0, states),
            totals=("exact", per_row(corpus, exact)),
            title=f"Outcome per Attempt, v0.3.0 to v0.6.3 — {corpus_title}",
            desc=f"{n_att} episodes: Opus 5.5 against six mcp-okn releases.",
            order=order,
        ),
        f"outcome-{corpus}.svg",
    )

    def f1_cell(a, qid, name, root, arm, i):
        rung = f1_band(a)
        stroke = (
            f' stroke="{MUTED}" stroke-width="1.4"' if F1_FILL[rung] == SURFACE else ""
        )
        value = a.get("f1")
        shown = f"{value:.3f}" if isinstance(value, int | float) else "not measured"
        return (F1_FILL[rung], stroke, f"{name} · {qid} · F1 {shown}")

    def mean_f1(att: list[tuple]) -> str:
        vals = [
            v if isinstance(v := a.get("f1"), int | float) and v > 0 else 0.0
            for a, *_ in att
        ]
        return f"{sum(vals) / len(vals):.2f}" if vals else "-"

    write(
        _grid(
            rows_for(corpus, f1_cell),
            legend=lambda x0: _swatch_legend(x0, F1_BANDS, F1_FILL),
            totals=("mean F1", per_row(corpus, mean_f1)),
            title=f"F1 per Attempt, v0.3.0 to v0.6.3 — {corpus_title}",
            desc=f"How nearly right each of {n_att} attempts was.",
            order=order,
        ),
        f"f1-{corpus}.svg",
    )

    write(
        heat_figure(
            corpus,
            f"Queries per Attempt, v0.3.0 to v0.6.3 — {corpus_title}",
            lambda a, *_: _queries(a),
            what="queries run",
            fmt_cell=lambda v: f"{v:.0f} {'query' if v == 1 else 'queries'}",
            fmt_legend=lambda v: f"{v:g}",
            fmt_total=lambda v: f"{v:.0f}",
            deadline=deadline,
            unit=" queries",
            missing="ran no queries",
            order=order,
        ),
        f"queries-{corpus}.svg",
    )

    write(
        heat_figure(
            corpus,
            f"Server Time per Attempt, v0.3.0 to v0.6.3 — {corpus_title}",
            lambda a, *_: _server_s(a),
            what="seconds spent inside the server",
            fmt_cell=lambda v: f"{v:.1f}s",
            fmt_legend=lambda v: f"{v:g}s",
            fmt_total=lambda v: f"{v:.0f}s",
            deadline=deadline,
            order=order,
        ),
        f"server-time-{corpus}.svg",
    )

    write(
        heat_figure(
            corpus,
            f"Cost per Attempt, v0.3.0 to v0.6.3 — {corpus_title}",
            lambda a, qid, root, arm, i: cost_of(root, qid, arm, i),
            what="US dollars",
            fmt_cell=lambda v: f"${v:.3f}",
            fmt_legend=lambda v: f"${v:.2f}",
            fmt_total=lambda v: f"${v:.2f}",
            deadline=f"{deadline} — no cost reported",
            missing="no cost reported",
            order=order,
        ),
        f"cost-{corpus}.svg",
    )


#: The overview's rows: (label, corpus, condition directory).
ARMS = (
    ("Single graph", "single", "mcp-okn-all-tools__kg-named"),
    ("Cross, KG named", "cross", "mcp-okn-all-tools__kg-named"),
    ("Cross, KG not named", "cross", "mcp-okn-all-tools__kg-not-named"),
    ("Cross, tools withheld", "cross", "WITHHELD"),
    ("Ontology", "ontology", "mcp-okn-all-tools__kg-named"),
)


def arm_numbers(corpus: str, arm: str) -> list[tuple[int, int, float]]:
    """(exact, attempts, queries per attempt) for each run, in :data:`RUNS` order."""
    out = []
    for _, pattern in RUNS:
        conditions = root_of(pattern, corpus) / "conditions"
        if arm == "WITHHELD":
            # v0.3.0 withholds 20 tools, later releases 22 (two more exist); the hash differs.
            path = sorted(conditions.glob("mcp-okn-all-tools__kg-named__no-*.json"))[0]
        else:
            path = conditions / f"{arm}.json"
        d = json.loads(path.read_text(encoding="utf-8"))
        att = [a for q in d["questions"] for a in q.get("attempts") or []]
        ran = sum(_queries(a) or 0 for a in att)
        out.append((sum(1 for a in att if a.get("exact")), len(att), ran / len(att)))
    return out


def overview_svg() -> str:
    """Two panels sharing one row per study arm: exact attempts, then queries.

    A grid shows where a difference lives; this shows how large it is, which is
    the first thing a reader of a version comparison asks. Bars rather than dots,
    because both quantities start at a true zero.
    """
    data = [(label, arm_numbers(corpus, arm)) for label, corpus, arm in ARMS]
    label_w = 190.0
    gap = 40.0
    top = 92.0
    bar_h = 11.0
    row_h = bar_h * len(RUNS) + 16
    panel_w = (1000 - 22 - label_w - gap - 18) / 2
    height = top + row_h * len(data) + 34

    x_a = 22 + label_w
    x_b = x_a + panel_w + gap
    q_max = max(q for _, runs in data for *_, q in runs)
    q_top = 2 * ((int(q_max) // 2) + 1)

    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {height:.0f}" '
        f'width="1000" height="{height:.0f}" '
        'font-family="system-ui, -apple-system, Segoe UI, sans-serif" role="img">',
        "<title>Exact Attempts and Queries per Attempt, v0.3.0 to v0.6.3</title>",
        "<desc>Five study arms, six runs each: Opus 5.5 on mcp-okn v0.3.0, "
        "v0.4.0, v0.5.0, v0.6.0, v0.6.2 and v0.6.3. Left, exact attempts out of 36; right, "
        "mean queries per attempt.</desc>",
        f'<rect width="1000" height="{height:.0f}" fill="{SURFACE}"/>',
        f'<text x="22" y="22" font-size="15" font-weight="600" fill="{INK}">'
        "Exact Attempts and Queries per Attempt, v0.3.0 to v0.6.3</text>",
    ]
    lx = 22.0
    for i, (band, _) in enumerate(RUNS):
        # The release alone: every run is claude-opus-5-5, and six full
        # "release · model" labels would not fit on one 1000-px line.
        name = band.split("\n")[0]
        out.append(
            f'<rect x="{lx:.1f}" y="41" width="10" height="10" rx="2" fill="{PALETTE[i]}"/>'
            f'<text x="{lx + 16:.1f}" y="50" font-size="12" fill="{SECONDARY}">'
            f"{escape(name)}</text>"
        )
        lx += 34 + 6.4 * len(name)

    def axis(
        x0: float, title: str, ticks: list[float], scale: float, origin: float = 0.0
    ) -> None:
        out.append(
            f'<text x="{x0:.1f}" y="{top - 14:.1f}" font-size="12" font-weight="600" '
            f'fill="{INK}">{escape(title)}</text>'
        )
        for t in ticks:
            x = x0 + (t - origin) * scale
            out.append(
                f'<line x1="{x:.1f}" y1="{top - 4:.1f}" x2="{x:.1f}" '
                f'y2="{top + row_h * len(data):.1f}" stroke="{GRID}"/>'
                f'<text x="{x:.1f}" y="{top + row_h * len(data) + 16:.1f}" '
                f'font-size="10.5" fill="{MUTED}" text-anchor="middle">{t:.0f}</text>'
            )

    # exact attempts: zoomed to 24..36, and the title says so, because every arm
    # sits in that band and a zero-based axis would flatten a six-attempt drop
    floor = 24
    scale_a = panel_w / (36 - floor)
    axis(
        x_a,
        f"Exact attempts of 36 (axis starts at {floor})",
        [24, 27, 30, 33, 36],
        scale_a,
        origin=floor,
    )
    scale_b = panel_w / q_top
    axis(
        x_b,
        "Queries per attempt",
        [float(t) for t in range(0, q_top + 1, 2)],
        scale_b,
    )

    for ri, (label, runs) in enumerate(data):
        y0 = top + ri * row_h
        out.append(
            f'<text x="22" y="{y0 + row_h / 2 + 2:.1f}" font-size="12.5" '
            f'fill="{INK}">{escape(label)}</text>'
        )
        for i, (exact, n, q) in enumerate(runs):
            y = y0 + 4 + i * bar_h
            w_a = max(0.0, (exact - floor) * scale_a)
            out.append(
                f'<rect x="{x_a:.1f}" y="{y:.1f}" width="{w_a:.1f}" height="{bar_h - 2:.1f}" '
                f'fill="{PALETTE[i]}"><title>{escape(label)} · '
                f"{escape(RUNS[i][0].replace(chr(10), ' · '))} · {exact}/{n} exact</title></rect>"
                f'<text x="{x_a + w_a + 4:.1f}" y="{y + bar_h - 3:.1f}" font-size="9.5" '
                f'fill="{SECONDARY}">{exact}</text>'
            )
            w_b = q * scale_b
            out.append(
                f'<rect x="{x_b:.1f}" y="{y:.1f}" width="{w_b:.1f}" height="{bar_h - 2:.1f}" '
                f'fill="{PALETTE[i]}"><title>{escape(label)} · '
                f"{escape(RUNS[i][0].replace(chr(10), ' · '))} · {q:.1f} queries per attempt"
                f"</title></rect>"
                f'<text x="{x_b + w_b + 4:.1f}" y="{y + bar_h - 3:.1f}" font-size="9.5" '
                f'fill="{SECONDARY}">{q:.1f}</text>'
            )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> None:
    """Build the overview and the fifteen per-corpus grids."""
    write(overview_svg(), "overview.svg")
    for corpus, title in CORPORA:
        corpus_figures(corpus, title)


if __name__ == "__main__":
    main()
