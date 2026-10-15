# Unprompted ontology expansion, on the local mcp-okn build

Three models — Opus 5, Sonnet 5, Haiku 4.5 — over twelve ontology records in one tool condition,
three attempts each: **108 episodes**, run 2026-09-04. Written up in [`SUMMARY.md`](SUMMARY.md) and
as self-contained HTML in [`SUMMARY.html`](SUMMARY.html).

Every record asks a question whose honest answer requires descending an ontology — MONDO disease
categories, GO biological process — without the prompt ever saying so. Six ask the question a
scientist would ask; the other six are `-exact` twins keyed to the un-expanded answer, which for five
of them is the empty table.

| What | Where |
|---|---|
| the runs, 36 episodes each | [`runs-opus-ontology_2/`](../runs-opus-ontology_2), [`runs-sonnet-ontology_2/`](../runs-sonnet-ontology_2), [`runs-haiku-ontology_2/`](../runs-haiku-ontology_2) |
| the corpus | [`benchmarks-ontology/`](../benchmarks-ontology) |
| the control queries | [`controls-ontology/`](../controls-ontology) |
| the F1 grid, for telling a near miss from a collapse | [`f1-by-model.svg`](f1-by-model.svg) |
| the single-graph floor, same build and settings | [`results-single_2/`](../results-single_2) |
| the tooling ablation, same build | [`results-cross_2/`](../results-cross_2) |

## The short version

**Expansion separates the models, and the server's expansion tool is not what delivers it.**

- **Opus 10/12 always exact, Sonnet 6/12, Haiku 4/12.** Opus is exact at least once on all twelve;
  Sonnet never gets two records, Haiku never gets six.
- **`expand_ontology_term` was called 0.06 times per record by Opus, 0.19 by Sonnet, and never once
  by Haiku.** Every model that succeeds writes `subClassOf*` into its own SPARQL. The tool this
  corpus is named for is not the mechanism behind any win.
- **`pankgraph-expand_hormonesecretion` splits the field cleanly.** Opus 3/3; Sonnet and Haiku both
  0/3, both reproducing the `A-root-term-only` control — two rows against fifteen, everything
  annotated to the GO root term with no descent to child terms.
- **Effort runs opposite to accuracy.** Haiku spends 2.3× Opus's endpoint time and 48% more SPARQL
  to score less than half as well. Cost inverts it: Haiku's arm cost $7.17 against Opus's $22.53,
  which is why the two budget readings order the models differently.
- **Haiku will not return nothing.** Of the fifteen attempts whose reference is the empty table it
  got eleven wrong; Opus and Sonnet got one each. Twice it answered the `-expand` question when
  asked the `-exact` one.

## Caveats

- **A standalone measurement, not a comparison.** The `_2` matches
  [`results-single_2/`](../results-single_2) and [`results-cross_2/`](../results-cross_2) in settings
  — same server, same efforts, same attempt count — so the three studies are comparable with each
  other. Nothing here is differenced against an earlier ontology run.
- **One condition, so no ablation.** Nothing here prices the tooling.
- **Five of fourteen controls cannot fire.** `A-root-term-only` keys to the empty table for all five
  MONDO categories, which is also the reference answer, so "stopped at the root" and "correctly
  returned nothing" are the same table. Only `hormonesecretion` has a non-empty root, and that is
  the one place A fired.
- **Most wrong answers are unexplained.** 8 of Sonnet's 11 and 17 of Haiku's 21 wrong episodes match
  no control.
- **One 0/3 record is a near-miss, not a collapse.** Sonnet scores 0/3 on
  `rdkg-expand_musculoskeletal` at precision and recall 0.933 on all three attempts — one wrong row
  of fifteen. Haiku's 0/3 on the same record only looks alike in the record-level table: its
  per-attempt F1s are 0.933, 0.160 and 0.267.
- **One episode hit the 900s deadline** (Sonnet, `rdkg-exact_neurological` attempt 3), so Sonnet's
  server-time and cost totals are lower bounds.
- **Haiku's score is not an ontology-specific weakness.** It misses 6 of 12 on the single-graph
  floor before any hierarchy is involved.

## Rebuilding

```
uv run python results-ontology_2/build_stats.py       # every number in SUMMARY.md, recomputed
uv run python results-ontology_2/build_comparison.py  # the eight figures
uv run python results-ontology_2/build_budget.py      # the tables in §8
uv run python results-ontology_2/build_html.py        # SUMMARY.html
./results-ontology_2/build_png.sh                     # PNG copies
uv run python build_readme_html.py                    # this README and every other
```
