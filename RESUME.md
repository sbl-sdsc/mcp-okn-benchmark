# State of the repository — 2026-10-17

All three studies are complete. The repository holds **two sweeps**: the `_2`
studies, three models each, and an Opus-only rerun of all three corpora against
mcp-okn v0.3.0 (`_v030`). The runs from before `_2` were deleted on 2026-09-04 as
obsolete, and every document that referenced them has been rewritten to stand
alone.

## What is here

| Study | Runs | Results | Episodes |
|---|---|---|---:|
| single-graph floor | `runs-{opus,sonnet,haiku}-single_2/` | `results-single_2/` | 108 |
| cross-graph, 3 arms | `runs-{opus,sonnet,haiku}-cross_2/` | `results-cross_2/` | 324 |
| ontology expansion | `runs-{opus,sonnet,haiku}-ontology_2/` | `results-ontology_2/` | 108 |
| v0.3.0 rerun, Opus only | `runs-opus-{single,cross,ontology}_v030/` | — | 180 |

720 recorded episodes, all against mcp-okn from a local checkout over stdio.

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
schema files by default), with the `_2` conditions unchanged: `--model opus`,
effort high, three attempts per record.

| Study / arm | `_2` Opus exact | `_v030` exact | `_2` queries/attempt | `_v030` queries/attempt |
|---|---:|---:|---:|---:|
| single | 35/36 | 36/36 | 5.6 | 2.7 |
| cross, KG named | 36/36 | 36/36 | 5.6 | 3.0 |
| cross, KG not named | 35/36 | 36/36 | 5.1 | 3.2 |
| cross, 20 tools withheld | 35/36 | 32/36 | 12.3 | 9.3 |
| ontology | 33/36 | 30/36 | 9.4 | 5.7 |

Queries fall in every arm, by 37% overall. Accuracy holds or rises wherever the
toolkit is complete and no hierarchy is involved, and drops by three attempts in
the ablated arm and in ontology. Every one of those misses has the right join or
hierarchy and the wrong columns, counts or filter. All 36 `expand` attempts
wrote `subClassOf*`.

**This is not a clean server comparison.** `--model opus` resolved to
`claude-opus-5` for `_2` and to `claude-opus-5-5` here, so every delta mixes the
two. The ablated arm withholds the server's helper tools, so its drop points
more to the model than to the build. Three records were reworded between the
sweeps (`biomarkerkg_single`, `biobricks-aopwiki_cross`, `pankgraph_cross`); the
other 33 prompts are byte-identical.

## Figures

Each study folder carries seven figures (ontology has eight), SVG plus 2× PNG.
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
- The `_v030` sweep has no `results-*` folder, no `SUMMARY.md` and no figures; the
  table above is its only write-up.
- Separating the server from the model in the `_v030` deltas needs a run of
  v0.3.0 with `--model claude-opus-5`.
