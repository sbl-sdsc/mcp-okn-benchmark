# The cross-graph study — what the tooling is worth

Three models — Opus 5, Sonnet 5, Haiku 4.5 — over twelve cross-graph joins in three tool conditions,
three attempts each: **324 episodes**. Written up in [`SUMMARY.md`](SUMMARY.md) and as
self-contained HTML in [`SUMMARY.html`](SUMMARY.html).

This is the only one of the three studies with an **ablation axis** — the full toolkit with the
graph named, the full toolkit with the graph withheld, and twenty of the twenty-three tools withheld
at the proxy — which is what lets it price the tooling rather than only measure the models. Read it
against [`results-single_2/`](../results-single_2), the floor, which says what each model can do when
nothing is in the way.

| What | Where |
|---|---|
| the three-arm runs, 108 episodes each | [`runs-opus-cross_2/`](../runs-opus-cross_2), [`runs-sonnet-cross_2/`](../runs-sonnet-cross_2), [`runs-haiku-cross_2/`](../runs-haiku-cross_2) |
| the corpus | [`benchmarks-cross/`](../benchmarks-cross) |
| the F1 grid, for telling a near miss from a collapse | [`f1-by-model.svg`](f1-by-model.svg) |
| the single-graph floor, same build and settings | [`results-single_2/`](../results-single_2) |
| unprompted ontology expansion, same build | [`results-ontology_2/`](../results-ontology_2) |

## The short version

**Removing twenty of the twenty-three tools barely moves accuracy and multiplies endpoint time by up
to 37×.**

- **Opus is at ceiling equipped** — 12/12 records always exact, mean F1 1.0000, zero flaky. The
  discovery and join-planning layer buys it no accuracy at all on this corpus.
- **Sonnet is flat under ablation** (8 → 8 records) and **Haiku collapses** (4 → 0 always exact,
  though 9 of 12 exact at least once).
- **The cost is paid at the endpoint.** Median server time per episode rises 11× for Opus, 37× for
  Sonnet, 7× for Haiku. To reach half its equipped score the ablated agent needs **12–38× the
  server-time budget but only 1.1–3.1× the token budget** — a study that priced only tokens would
  conclude the tools were worth nothing.
- **The leak guard fired 328 times** in the ablated arm — 24 for Opus, 98 for Sonnet, 206 for Haiku.
  The weakest model spent by far the most effort trying to recover what had been taken away.

## Two records that were wrong about themselves

The ablation arm diagnosed a corpus defect. Under the old prompts, `ncipidkg_cross` scored **0/3
equipped, 0/3 with the KG unnamed, and 3/3 ablated**: the arm that could not see the server's
metadata was the only one that got it right. The cause was a crosswalk recipe phrasing a recall
optimisation as an instruction — *"TWO LEGS, both required"*, one leg being `owl:sameAs`, which in
ncipidkg is an alias table rather than an entity mapping.

Fixing the server was necessary but not sufficient. The agent's answer turned out to be the
benchmark's own key with `owl:sameAs?` added, row for row — the two disagreed about whether a
variant recorded under a secondary accession counts, and the prompt never said. Both `ncipidkg_cross`
and `nde_cross` were tightened in the corpus, and both now pass in every arm that is not simply hard.
The tightened prose cost the ablated arm nothing: Opus scores 11 records at F1 0.9722 under both the
old and the new wording.

**Every episode in this study ran against the final corpus.** Sonnet and Haiku ran after the edits;
Opus's affected records were re-run under `--resume`, which refuses to reuse an episode whose
recorded `prompt.txt` no longer matches.

## Caveats

- **The §4 attribution is an Opus result.** It rests on Opus's ablated arm being frozen across
  builds. Sonnet's moved on six of twelve records; Haiku's is flaky on nine. Not a general property.
- **n is small and Haiku is noisy.** Flaky counts are 8, 7 and 9 of 12 across Haiku's arms, so most
  of its comparisons sit inside run-to-run variance.
- **Four of 324 episodes hit the 900s deadline**, so server-time and cost totals are lower bounds in
  three of the nine cells.
- **The ablation is coarse** — twenty tools at once measures the layer, not any single tool.

## Rebuilding

```
uv run python results-cross_2/build_stats.py       # every number in SUMMARY.md, recomputed
uv run python results-cross_2/build_comparison.py  # the seven figures
uv run python results-cross_2/build_budget.py      # the tables in §9
uv run python results-cross_2/build_html.py        # SUMMARY.html
./results-cross_2/build_png.sh                     # PNG copies
uv run python build_readme_html.py                 # this README and every other
```
