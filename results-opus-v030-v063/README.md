# mcp-okn v0.3.0 through v0.6.3 — Opus 5.5 only

Sixteen figures comparing six mcp-okn releases on all three corpora, plus the scripts that build
them. The comparison is written up in [`SUMMARY.md`](SUMMARY.md), which also exists as
self-contained HTML — [`SUMMARY.html`](SUMMARY.html), with the figures embedded — rebuilt by
`uv run python results-opus-v030-v063/build_html.py`.

[`results-opus-v010-v030/`](../results-opus-v010-v030/README.md) compared v0.1.0 with v0.3.0. This
one holds the model fixed at `claude-opus-5-5` and compares v0.3.0 with the three releases that
followed, which target token use, query time and failed queries, with v0.6.2, which speeds up the crosswalk join recipes, and with v0.6.3, which rewrites a slow
query shape and adds an rdkg note and crosswalk. Six runs of 180 episodes:

| Run | Runs roots | Reads as |
|---|---|---|
| mcp-okn v0.3.0 | `runs-opus-{single,cross,ontology}_v030/` | the Opus 5.5 run of `results-opus-v010-v030/`, reused: **the baseline** |
| mcp-okn v0.4.0 | `runs-opus-{single,cross,ontology}_v040/` | compact replies, reply budgets, timeouts, `lookup_term`, zero-row diagnosis, refusing certain-to-fail queries, standard and KG prefixes, gateway retries |
| mcp-okn v0.5.0 | `runs-opus-{single,cross,ontology}_v050/` | shorter tool descriptions, schemas fetched in one turn, leaner replies, ASK results |
| mcp-okn v0.6.0 | `runs-opus-{single,cross,ontology}_v060/` | core tools loaded upfront in Claude Code, `query_template` in the reply's prefixes |
| mcp-okn v0.6.2 | `runs-opus-{single,cross,ontology}_v062/` | 52 faster crosswalk join skeletons, the opt-in `# okn:prefilter` prefilter; with 0.6.1, `lookup_term` loaded upfront |
| mcp-okn v0.6.3 | `runs-opus-{single,cross,ontology}_v063/` | `VALUES` feeding an open predicate rewritten inline, `lookup_term`'s `VALUES` inside each branch, an rdkg usage note, the rdkg-to-Expression-Atlas gene crosswalk |

Each root from v0.4.0 on names its release in `mcp-okn-commit.txt`. The v0.4.0, v0.6.2 and v0.6.3 runs
are the release tag, unmodified. The v0.5.0 and v0.6.0 runs were recorded during development as an uncommitted patch on the
previous release; that code is the release's, which differs only in the version string (and, for
v0.5.0, three README rows). `command.txt` and the logs in those roots keep the paths they ran under.

| Figure | Shows |
|---|---|
| [`overview.svg`](overview.svg) | exact attempts and queries per attempt, every study arm, all six runs |
| `outcome-{single,cross,ontology}.svg` | what each attempt produced — right rows and order, right rows in the wrong order, wrong rows, or nothing |
| `f1-{single,cross,ontology}.svg` | how nearly right each attempt was, in five F1 bands |
| `queries-{single,cross,ontology}.svg` | how many queries each attempt ran |
| `cost-{single,cross,ontology}.svg` | what each attempt cost, in US dollars |
| `server-time-{single,cross,ontology}.svg` | seconds each attempt spent inside the server — indicative only, since v0.3.0 ran three weeks before the others on a shared endpoint (SUMMARY.md §6) |

Each figure has a PNG copy beside it at 2× for venues that will not take SVG, rebuilt by
`./results-opus-v030-v063/build_png.sh`.

## How to read the grids

They share the layout of the `_2` studies' grids, so a square here means what it means there.
**Bands** are the six runs, labeled with the release and the model ID. **Rows** within a band are
the tool conditions: one for single and ontology, three for cross. The withheld row reads "−20 tools"
for v0.3.0 and "−22 tools" for the later releases, because they have one more tool and also withhold
`get_valid_contrasts`; both leave the agent `sparql_query` and `expand_ontology_term`. **Columns** are
the twelve records, three squares each, one per attempt. On the ontology figures each question sits
immediately before its `-exact` twin.

## Rebuilding

```
uv run python results-opus-v030-v063/build_stats.py        # every table in SUMMARY.md
uv run python results-opus-v030-v063/build_comparison.py   # the sixteen SVGs
./results-opus-v030-v063/build_png.sh                      # 2x PNG copies
uv run python results-opus-v030-v063/build_html.py         # SUMMARY.html
```

All four read the eighteen runs roots directly; nothing here re-runs an agent or touches an endpoint.
