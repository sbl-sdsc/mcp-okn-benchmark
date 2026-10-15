# Cross-model figures — the single-graph floor

Seven figures putting all three models on one pair of axes, plus the scripts that build them. The
study is written up in [`SUMMARY.md`](SUMMARY.md), which reads them in order; the per-question
detail behind them is in [`QUESTIONS.md`](QUESTIONS.md). Both also exist as self-contained HTML —
[`SUMMARY.html`](SUMMARY.html) and [`QUESTIONS.html`](QUESTIONS.html), with the figures embedded and
nothing to resolve — rebuilt by `uv run python results-single_2/build_html.py`.

This is the **floor** the other two studies are read against: twelve questions, one per knowledge
graph, no join and no hierarchy. The corpus is [`benchmarks-single/`](../benchmarks-single); the
server is mcp-okn from a local checkout over stdio, probing at 23 tools and 17,413 characters of
instructions.

**The three arms are not build-identical.** Sonnet and Haiku ran on `3ee9662` (2026-09-02); Opus on
`c9e73ea` (2026-09-04), two commits later. §1 of [`SUMMARY.md`](SUMMARY.md) shows the difference is
invisible in this corpus — Opus was run on both builds, ten of twelve records scored identically,
and the two that moved cancelled — but a small between-arm difference cannot be attributed.

| Figure | Shows |
|---|---|
| [`outcome-by-model.svg`](outcome-by-model.svg) | what each attempt produced — right rows and order, right rows in the wrong order, wrong rows, or nothing |
| [`f1-by-model.svg`](f1-by-model.svg) | how nearly right each attempt was — five F1 bands, so a near miss reads as a near miss rather than as a failure |
| [`server-time-by-model.svg`](server-time-by-model.svg) | seconds each attempt spent inside the server under test |
| [`queries-by-model.svg`](queries-by-model.svg) | how many queries each attempt ran |
| [`cost-by-model.svg`](cost-by-model.svg) | what each attempt cost, in US dollars |
| [`budget-by-server-time.svg`](budget-by-server-time.svg) | how many answers each model could still afford at a given endpoint budget |
| [`budget-by-cost.svg`](budget-by-cost.svg) | the same, with tokens as the scarce resource |

Each figure has a PNG copy beside it at 2× for venues that will not take SVG. The SVGs are the
source; the PNGs are derived and rebuilt by `./results-single_2/build_png.sh`.

## How to read the grids

The first four share one layout, so any two can be compared square for square. The two budget
figures are a different idiom.

**Rows** are the three models, one band each, labeled with the reasoning effort it ran at underneath
its name. This corpus has a single condition — the full toolkit with the graph named — so each model
contributes one row rather than several.

**Columns** are the twelve questions, three squares each: one per attempt, left to right.

**Shading** on the three quantitative figures is logarithmic and *diverging about the median
attempt*: blue is below typical, red above. The neutral midpoint is the median of the whole figure
and the legend states its value. This encodes deviation rather than raw magnitude, which is what
makes an outlier visible; the ramp's two ends still carry their absolute values.

**No attempt in this study was killed at the 900s agent deadline, and none was blocked** — so
nothing in these figures is a harness artefact.

## What the figures show

`outcome-by-model.svg` carries the headline: Opus 35 of 36 attempts right rows *and* right order,
Sonnet 29, Haiku 25. Sonnet is the only model with *right rows, wrong order* squares, and it has one.
The two hardest columns are `rdkg` and `prokn` at 4/9 and 5/9; four columns are 9/9.

`f1-by-model.svg` grades the wrong attempts rather than scoring them. It shows that on this corpus a
miss is often a nearly-right answer — 7 of 18 wrong attempts clear F1 0.90 — which is emphatically
not true of the cross-graph corpus, where 5 of 75 do.

`server-time-by-model.svg` and `queries-by-model.svg` read together: Haiku's median episode spends
about twice Opus's server time and runs the most queries, for six always-exact records against
eleven. Those extra queries are recovery attempts rather than progress.

`cost-by-model.svg` and the two budget figures answer the deployment question rather than the
capability one. Total cost is $20.56 for 108 episodes, and the ranking is not stable across budgets:
below $0.25 an episode it inverts, with Haiku answering 16 at a 10-cent cap where Opus answers 1.

## Caveats carried by this folder

- **Timings are stdio against a local checkout**, so they measure this setup rather than a
  deployment. No accuracy claim rests on them.
- **A rotted answer key was repaired first.** `ncipidkg_single` had rotted to 0 rows against upstream
  namespace drift and was repointed at `https://www.ndexbio.org/vocab/ncipid/`, returning 87 rows.
  `ncipidkg` is the column to read most carefully, because its key is newer than the corpus around
  it. `benchmarks-cross/ncipidkg_cross.rq` carried the same dead prefix and has been repointed too.
- **n is small.** 12 records, 3 attempts. The wide ranking — 11 / 9 / 6 records always exact — is
  safe; a one-record difference is one or two episodes.

## Rebuilding

```
uv run python results-single_2/build_comparison.py    # the six SVGs
uv run python results-single_2/build_budget.py        # the budget tables in SUMMARY.md §8
uv run python results-single_2/build_html.py          # SUMMARY.html, QUESTIONS.html
./results-single_2/build_png.sh                       # 2x PNG copies
```

`build_comparison.py` and `build_budget.py` read `runs-{opus,sonnet,haiku}-single_2/` directly and
will refuse to run against an incomplete matrix, so a partial run cannot silently produce a figure
that looks whole. The markdown is the source for the HTML; edit it and rebuild rather than editing
the HTML.
