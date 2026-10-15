# State of the repository — 2026-09-05

All three studies are complete and the repository holds **one sweep only**. The
earlier runs and their results were deleted on 2026-09-04 as obsolete, and every
document that referenced them has been rewritten to stand alone.

## What is here

| Study | Runs | Results | Episodes |
|---|---|---|---:|
| single-graph floor | `runs-{opus,sonnet,haiku}-single_2/` | `results-single_2/` | 108 |
| cross-graph, 3 arms | `runs-{opus,sonnet,haiku}-cross_2/` | `results-cross_2/` | 324 |
| ontology expansion | `runs-{opus,sonnet,haiku}-ontology_2/` | `results-ontology_2/` | 108 |

540 recorded episodes, all against mcp-okn from a local checkout over stdio.

**The single-graph Opus arm is on a later build than its siblings.** Sonnet and
Haiku ran 2026-09-02 on `3ee9662`; Opus ran 2026-09-04 on `c9e73ea`. Opus was run
on both, and the difference is not visible in that corpus — ten of twelve records
scored identically, `biomarkerkg` and `rdkg` swapped, totals unchanged. §1 of
`results-single_2/SUMMARY.md` records it.

## What was deleted, and why

`runs-{opus,sonnet,haiku}-{single,cross}/`, `runs-opus-cross_3/`,
`runs-opus-cross_4/`, `results-single/`, `results-cross/`, `results-ontology/`
and `archive/` — 56 MB. The repository is not under version control, so these are
gone rather than recoverable.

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
