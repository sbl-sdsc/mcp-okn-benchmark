# mcp-okn v0.1.0 against v0.3.0 — Opus only

Sixteen figures comparing two builds of mcp-okn on all three corpora, plus the scripts that build
them. The comparison is written up in [`SUMMARY.md`](SUMMARY.md), which also exists as
self-contained HTML — [`SUMMARY.html`](SUMMARY.html), with the figures embedded — rebuilt by
`uv run python results-opus-v010-v030/build_html.py`.

The three `_2` studies hold the server fixed and compare three models. This one holds the model
family fixed and compares server builds, in three runs of 180 episodes:

| Run | Runs roots | Reads as |
|---|---|---|
| mcp-okn v0.1.0 · `claude-opus-5` | `runs-opus-{single,cross,ontology}_2/` | the Opus arm of the `_2` studies, reused |
| mcp-okn v0.3.0 · `claude-opus-5` | `runs-opus5-{single,cross,ontology}_v030/` | against the first: **the server comparison** |
| mcp-okn v0.3.0 · `claude-opus-5-5` | `runs-opus-{single,cross,ontology}_v030/` | against the second: **the model comparison** |

The middle run exists because `--model opus` resolved to `claude-opus-5` in September and to
`claude-opus-5-5` in October. Without it, every difference would mix the build and the model.

| Figure | Shows |
|---|---|
| [`overview.svg`](overview.svg) | exact attempts and queries per attempt, every study arm, all three runs |
| `outcome-{single,cross,ontology}.svg` | what each attempt produced — right rows and order, right rows in the wrong order, wrong rows, or nothing |
| `f1-{single,cross,ontology}.svg` | how nearly right each attempt was, in five F1 bands |
| `queries-{single,cross,ontology}.svg` | how many queries each attempt ran |
| `cost-{single,cross,ontology}.svg` | what each attempt cost, in US dollars |
| `server-time-{single,cross,ontology}.svg` | seconds each attempt spent inside the server — drawn, but not comparable across the two sweeps (SUMMARY.md §6) |

Each figure has a PNG copy beside it at 2× for venues that will not take SVG, rebuilt by
`./results-opus-v010-v030/build_png.sh`.

## How to read the grids

They share the layout of the `_2` studies' grids, so a square here means what it means there.
**Bands** are the three runs, labeled with the build and the resolved model ID. **Rows** within a
band are the tool conditions: one for single and ontology, three for cross. **Columns** are the
twelve records, three squares each, one per attempt. On the ontology figures each question sits
immediately before its `-exact` twin.

## Rebuilding

```
uv run python results-opus-v010-v030/build_stats.py        # every table in SUMMARY.md
uv run python results-opus-v010-v030/build_comparison.py   # the sixteen SVGs
./results-opus-v010-v030/build_png.sh                      # 2x PNG copies
uv run python results-opus-v010-v030/build_html.py         # SUMMARY.html
```

All four read the nine runs roots directly; nothing here re-runs an agent or touches an endpoint.
