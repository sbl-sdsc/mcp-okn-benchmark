# mcp-okn v0.3.0 against the perf rounds (0.4.0, 0.5.0, 0.6.0) — Opus 5.5 only

Sixteen figures comparing five builds of mcp-okn on all three corpora, plus the scripts that build
them. The comparison is written up in [`SUMMARY.md`](SUMMARY.md), which also exists as
self-contained HTML — [`SUMMARY.html`](SUMMARY.html), with the figures embedded — rebuilt by
`uv run python results-opus-v030-perf/build_html.py`.

[`results-opus-v010-v030/`](../results-opus-v010-v030/README.md) compared v0.1.0 with v0.3.0. This
one holds the model fixed at `claude-opus-5-5` and compares v0.3.0 with four rounds of perf work
(the `perf/benchmark-efficiency` branch, then `perf/round-3` and `perf/round-4`), which target token
use, query time and failed queries. Five runs of 180 episodes:

| Run | Runs roots | Reads as |
|---|---|---|
| mcp-okn v0.3.0 | `runs-opus-{single,cross,ontology}_v030/` | the Opus 5.5 run of `results-opus-v010-v030/`, reused: **the baseline** |
| perf round 1 | `runs-opus-{single,cross,ontology}_perf/` | compact replies, reply budgets, timeouts, `lookup_term` |
| perf round 2 | `runs-opus-{single,cross,ontology}_perf2/` | adds zero-row diagnosis, refusing certain-to-fail queries, standard prefixes, gateway retries |
| perf round 3 | `runs-opus-{single,cross,ontology}_perf3/` | on top of 0.4.0: shorter tool descriptions, schemas fetched in one turn, leaner replies, ASK results |
| perf round 4 | `runs-opus-{single,cross,ontology}_perf4/` | on top of 0.5.1: core tools loaded upfront in Claude Code, `query_template` in the reply's prefixes |

Round 2 plus the changes in SUMMARY.md §6 was merged as mcp-okn **0.4.0**, round 3 as **0.5.0**, and round 4 as **0.6.0**. The perf
builds the runs used are not commits: each perf runs root holds `mcp-okn-base-commit*.txt` and the
`mcp-okn-perf*.patch` applied on top of it.

| Figure | Shows |
|---|---|
| [`overview.svg`](overview.svg) | exact attempts and queries per attempt, every study arm, all five runs |
| `outcome-{single,cross,ontology}.svg` | what each attempt produced — right rows and order, right rows in the wrong order, wrong rows, or nothing |
| `f1-{single,cross,ontology}.svg` | how nearly right each attempt was, in five F1 bands |
| `queries-{single,cross,ontology}.svg` | how many queries each attempt ran |
| `cost-{single,cross,ontology}.svg` | what each attempt cost, in US dollars |
| `server-time-{single,cross,ontology}.svg` | seconds each attempt spent inside the server — indicative only, since v0.3.0 ran three weeks before the perf runs on a shared endpoint (SUMMARY.md §7) |

Each figure has a PNG copy beside it at 2× for venues that will not take SVG, rebuilt by
`./results-opus-v030-perf/build_png.sh`.

## How to read the grids

They share the layout of the `_2` studies' grids, so a square here means what it means there.
**Bands** are the five runs, labeled with the build and the model ID. **Rows** within a band are the
tool conditions: one for single and ontology, three for cross. The withheld row reads "−20 tools" for
v0.3.0 and "−22 tools" for perf, because the perf builds have one more tool and also withhold
`get_valid_contrasts`; both leave the agent `sparql_query` and `expand_ontology_term`. **Columns** are
the twelve records, three squares each, one per attempt. On the ontology figures each question sits
immediately before its `-exact` twin.

## Rebuilding

```
uv run python results-opus-v030-perf/build_stats.py        # every table in SUMMARY.md
uv run python results-opus-v030-perf/build_comparison.py   # the sixteen SVGs
./results-opus-v030-perf/build_png.sh                      # 2x PNG copies
uv run python results-opus-v030-perf/build_html.py         # SUMMARY.html
```

All four read the fifteen runs roots directly; nothing here re-runs an agent or touches an endpoint.
