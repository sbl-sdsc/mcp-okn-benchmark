# State of the repository — 2026-10-17

All four studies are complete. The repository holds **two sweeps**: the `_2`
studies, three models each on mcp-okn v0.1.0, and an Opus-only rerun of all three
corpora against mcp-okn v0.3.0 (`_v030`), written up as its own study. The runs from before `_2` were deleted on 2026-09-04 as
obsolete, and every document that referenced them has been rewritten to stand
alone.

## What is here

| Study | Runs | Results | Episodes |
|---|---|---|---:|
| single-graph floor | `runs-{opus,sonnet,haiku}-single_2/` | `results-single_2/` | 108 |
| cross-graph, 3 arms | `runs-{opus,sonnet,haiku}-cross_2/` | `results-cross_2/` | 324 |
| ontology expansion | `runs-{opus,sonnet,haiku}-ontology_2/` | `results-ontology_2/` | 108 |
| v0.1.0 against v0.3.0, Opus only | `runs-opus5-*_v030/`, `runs-opus-*_v030/` | `results-opus-v010-v030/` | 360 |

900 recorded episodes, all against mcp-okn from a local checkout over stdio.

**The single-graph Opus arm is on a later build than its siblings.** Sonnet and
Haiku ran 2026-09-02 on `3ee9662`; Opus ran 2026-09-04 on `c9e73ea`. Opus was run
on both, and the difference is not visible in that corpus — ten of twelve records
scored identically, `biomarkerkg` and `rdkg` swapped, totals unchanged. §1 of
`results-single_2/SUMMARY.md` records it.

## What was deleted, and why

`runs-{opus,sonnet,haiku}-{single,cross}/`, `runs-opus-cross_3/`,
`runs-opus-cross_4/`, `results-single/`, `results-cross/`, `results-ontology/`
and `archive/` — 56 MB. The repository was not under version control then, so
these are gone rather than recoverable.

The intermediate test runs of 2026-10-16 (`runs-opus-single_{void,curated}*`,
`runs-opus-cross_void*`) were removed on 2026-10-17 once the `_v030` sweep
replaced them. Unlike the runs above, they are recoverable from `836c7ec`.

The consequence was that the `_2` studies were written as paired comparisons
against them: parenthetical baselines, an old→new delta table, and framing that
opened "this is a rerun of". All of that has been rewritten. No document now
quotes a number that cannot be recomputed from the episodes on disk.

Two things are quoted from deleted episodes and are now unverifiable, and both say
so in place:

- `results-cross_2/SUMMARY.md` §4, the before-and-after for the two tightened
  prompts. The prose is the only surviving record of the pre-fix episodes.
- The same section's attribution caveat, which rests on Opus's ablated arm having
  been frozen across two builds.

## Headline results

**Floor** — Opus 11/12 records always exact, Sonnet 9/12, Haiku 6/12.

**Cross-graph** — removing twenty of the twenty-three tools barely moves accuracy
and multiplies endpoint time by up to 37×. Opus is at ceiling equipped (12/12);
Haiku collapses under ablation to 0 always-exact.

**Ontology** — Opus 10/12, Sonnet 6/12, Haiku 4/12. `expand_ontology_term` was
called 0.06 times per record by Opus, 0.19 by Sonnet and never by Haiku: every
model that succeeds writes `subClassOf*` into its own SPARQL, so the tool the
corpus is named for is not the mechanism behind any win.

## The v0.3.0 rerun

Run 2026-10-17 against mcp-okn `78b7317` (v0.3.0, which reads the VoID-built
schema files by default), with the `_2` conditions otherwise unchanged. It was run
twice, because `--model opus` had moved from `claude-opus-5` to `claude-opus-5-5`
between the sweeps: once under the alias (`runs-opus-*_v030/`) and once pinned to
`claude-opus-5` (`runs-opus5-*_v030/`). The pinned run is the server comparison;
the pair on v0.3.0 is the model comparison.
[`results-opus-v010-v030/SUMMARY.md`](results-opus-v010-v030/SUMMARY.md) has it all.

| Study / arm | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|
| exact attempts, all five arms | 174/180 | 168/180 | 170/180 |
| queries per attempt | 7.6 | 6.4 | 4.8 |
| cost | $87.58 | $108.83 | $61.97 |

With the model fixed, v0.3.0 holds accuracy on the single- and cross-graph corpora
with 17% fewer queries, about 40% fewer where the graph is named, and costs 24%
more because `get_schema` replies are more than twice as long. The ontology corpus
drops from 33 to 27 exact on three records, every miss a counting difference on a
correctly expanded set. Three prompts were reworded between the sweeps, and the
endpoint now runs slow queries past the 120 s client timeout rather than failing
them with a 429; both are in that summary's §6.

## Figures

Each `_2` study folder carries seven figures (ontology has eight), and
`results-opus-v010-v030/` sixteen, all SVG plus 2× PNG.
`f1-by-model.svg` was added on 2026-09-04 and grades wrong attempts in five F1
bands rather than scoring them right or wrong — it is what distinguishes a
one-row miss from a collapse, and it caught two incorrect claims in the prose on
its first reading.

## Rebuilding

```bash
uv run python results-single_2/build_comparison.py     # and the cross_2 / ontology_2 siblings
./results-single_2/build_png.sh
uv run python results-single_2/build_html.py
uv run python build_readme_html.py                     # every README; --check in CI
uv run python build_paper_tables.py                    # the manuscript's four tables
```

## Still open

- `results-cross_2/` and `results-ontology_2/` have no `QUESTIONS.md`;
  `results-single_2/` does.
- `results-ontology_2/build_stats.py` exists; the other two studies have no
  equivalent, so their summaries are checked by hand rather than recomputed.
- The v0.3.0 ontology drop rests on three records at three attempts each; a rerun
  of `benchmarks-ontology` at more attempts would say whether it is real.
