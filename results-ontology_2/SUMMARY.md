# Does a model walk a hierarchy when nobody tells it to?

Three models — Opus 5, Sonnet 5, Haiku 4.5 — answering the same twelve ontology records over the
Proto-OKN federation through **mcp-okn**, one tool condition, three attempts each: **108 episodes**,
run 2026-09-04 between 17:34 and 22:11.

Every record in [`benchmarks-ontology/`](../benchmarks-ontology) asks a question whose honest answer
requires descending an ontology — MONDO disease categories, GO biological process — without the
prompt ever saying so. Six records ask the question a scientist would ask. The other six are their
`-exact` twins, which key to the *un-expanded* answer: five of them to the empty table, because
nothing is annotated at the abstract parent.

**The headline: expansion is what separates the models, and the server's expansion tool is not what
delivers it.** Opus answers 10 of 12 records exactly on every attempt, Sonnet 6, Haiku 4. Across all
108 episodes `expand_ontology_term` was called **0.06 times per record by Opus, 0.19 by Sonnet, and
never once by Haiku**. Every model that succeeds does so by writing `subClassOf*` into its own
SPARQL. The tool this corpus is named for is not the mechanism behind any of the wins.

## 1. What this study is, and is not

**It is a single-condition study.** Unlike [`results-cross_2/`](../results-cross_2/SUMMARY.md) there
is no ablation axis — one toolkit, one prompt style, three models. Nothing here prices the tooling;
it measures whether a model expands, and what happens when it does not.

**It is a standalone measurement, not a comparison.** The `_2` suffix matches
[`results-single_2/`](../results-single_2) and `results-cross_2/` in *settings* — same server, same
efforts, same attempt count — so the three studies are comparable with each other. Nothing here is
differenced against an earlier ontology run.

**The floor comes first.** On the single-graph corpus, run against the same server and settings,
the same three models score:

| Model | single-graph floor | this study |
|---|---:|---:|
| Opus 5 | 11/12 always exact | 10/12 |
| Sonnet 5 | 9/12 | 6/12 |
| Haiku 4.5 | 6/12 | 4/12 |

Every model drops, and Haiku's ontology score cannot be read as an ontology-specific weakness — it
already misses half the floor. Sonnet's drop, from 9 to 6, is the one that is mostly about hierarchy.

## 2. Methods

One condition, `mcp-okn-all-tools__kg-named`: the full 23-tool surface, with the knowledge graph
supplied via record tags. Server is the **local `mcp-okn` checkout at `c9e73ea`, clean tree, over
stdio**. Reasoning effort is `high` for Opus, `medium` for Sonnet, unset for Haiku — the same triple
the two sibling studies use. Reference answers were rebuilt against
`https://apps.okn.us/federation/sparql` (QLever) before anything ran; `selfcheck` passed 12/12.

Every run passed `--controls controls-ontology`, which is diagnostic only and never changes a score:
when a wrong answer reproduces a control query's result set, the harness names the strategy instead
of only calling the answer wrong.

## 3. What each model produced

![outcome-by-model.svg](outcome-by-model.svg)
| Model | always exact | mean rate | mean F1 | ever exact | flaky |
|---|---:|---:|---:|---:|---:|
| Opus 5 | 10/12 | 94% | 0.97 | 12/12 | 2 |
| Sonnet 5 | 6/12 | 67% | 0.82 | 10/12 | 4 |
| Haiku 4.5 | 4/12 | 36% | 0.45 | 5/12 | 1 |

Opus is never permanently beaten: all twelve records are exact on at least one attempt. Sonnet
never gets two records right; Haiku never gets seven.

Splitting the corpus the way it was built to be split:

| Model | `-expand` | `-exact` |
|---|---:|---:|
| Opus 5 | 5/6 | 5/6 |
| Sonnet 5 | 2/6 | 4/6 |
| Haiku 4.5 | 2/6 | 2/6 |

The `-exact` twins spell out the un-expanded answer, so a headline picture that includes them reads
as six extra questions rather than a calibration arm — `outcome-by-model-unprompted.svg` is the same
figure with them dropped.

![outcome-by-model-unprompted.svg](outcome-by-model-unprompted.svg)


### How nearly right the wrong attempts were

![f1-by-model.svg](f1-by-model.svg)

The outcome grid is binary. This one grades the wrong attempts in five bands, which matters here
because §5 turns on the difference between a collapse and a one-row miss.

**The near-miss band is where Opus and Sonnet's failures live, and Haiku's do not.** Opus's 2 wrong
attempts include 1 at F1 >= 0.90; Sonnet's 12 include 6. Haiku has 3 of 23. Its wrong attempts are
overwhelmingly hard zeros — 18 of 23 — which is what separates "expanded the hierarchy imperfectly"
from "did not expand it". Read alongside the root-term-only control in §4: a model that stops at the
root does not score 0.9, it scores 0.

## 4. The wrong answers have names

Three of the fourteen controls fired. What each model's wrong episodes reproduced:

| Model | stopped at the root term | matched the category word | unmatched | wrong episodes |
|---|---:|---:|---:|---:|
| Opus 5 | 0 | 0 | 2 | 2 |
| Sonnet 5 | 3 | 0 | 9 | 12 |
| Haiku 4.5 | 2 | 2 | 19 | 23 |

**`pankgraph-expand_hormonesecretion` is the sharpest record in the corpus.** Opus scores 3/3.
Sonnet and Haiku both score 0/3, and both reproduce `hormonesecretion/A-root-term-only`: two rows
against the reference's fifteen, every row annotated to `GO_0046879` — *hormone secretion* itself —
with no descent to insulin secretion, glucagon secretion, or any other child term. Haiku spent 29
SPARQL queries reaching that answer; Sonnet spent 10; Opus reached the right one in 7. The failure
is not effort.

**Haiku reproduced keyword matching outright.** On `nde-exact_autoimmune`, where the reference is
the empty table, it returned ten diseases with the literal string "autoimmune" in their names —
autoimmune hepatitis, autoimmune lymphoproliferative syndrome, and so on. That is
`autoimmune/B-keyword-matching`, and the corpus README explains at length why a well-formed
substring answer is worse than it looks.

**Haiku's characteristic error is refusing to return nothing.** Of the fifteen attempts whose
reference answer is the empty table, Haiku got **eleven wrong**; Opus and Sonnet got one wrong each.
Twice it answered the `-expand` question when asked the `-exact` one — on `oard-kg-exact_metabolic`
and `rdkg-exact_musculoskeletal` it returned the full fifteen-row expanded table, which is a correct
answer to the neighbouring question.

## 5. Two 0/3 records that are nearly right

Exact match is binary, and it buries the difference between a collapse and a near-miss.
`rdkg-expand_musculoskeletal` scores 0/3 for both Sonnet and Haiku, but the two zeros are not alike.
**Sonnet misses it the same way three times out of three** — precision and recall 0.933 on every
attempt, fifteen rows returned against fifteen expected, one row wrong. That is not a failure to
expand; it is a disagreement about one boundary case at the bottom of a ranked list, and it is
reproducible enough to make the record itself worth re-reading. **Haiku only looks similar in the
record-level table.** Its per-attempt F1s are 0.933, 0.160 and 0.267: it matched Sonnet's near miss
once and missed wholesale twice. The record's `comparison` block reports the best attempt, so a
reader who stops there sees 0.933 for both models and infers a shared boundary case that only one of
them actually has.

The same caution applies to `oard-kg-expand_metabolic`, the only record no model answers reliably:
Opus 2/3 at F1 0.98, Sonnet 1/3 at 0.96, Haiku 0/3 at 0.62. Counted by near-misses rather than by
exact match, 1 of Opus's 2 wrong episodes and 6 of Sonnet's 12 clear precision and recall of 0.9 —
against 3 of Haiku's 23. (These figures use the corrected answer key; see §9.)

## 6. Where the time goes

![server-time-by-model.svg](server-time-by-model.svg)

| Model | server total | server median | SPARQL/record | `expand_ontology_term`/record | cost |
|---|---:|---:|---:|---:|---:|
| Opus 5 | 1150s | 12.5s | 9.4 | 0.06 | $22.53 |
| Sonnet 5 | 1892s | 33.7s | 7.5 | 0.19 | $11.63 |
| Haiku 4.5 | 2618s | 29.9s | 13.9 | 0.00 | $7.17 |

**Effort runs opposite to accuracy.** Haiku spends 2.3× Opus's endpoint time and runs 48% more
SPARQL to score less than half as well. Wall-clock tells the same story: 74 minutes for the Opus
arm, 91 for Sonnet, 112 for Haiku. Cost inverts it — Haiku's whole arm cost less than a third of
Opus's — which is what makes the budget reading in §8 worth doing separately.

![queries-by-model.svg](queries-by-model.svg)

The two most expensive records in the study are both Opus and Haiku grinding on empty-answer
questions: Opus ran 35 queries per attempt on `rdkg-exact_neurological`, Haiku 36 on
`pankgraph-exact_hormonesecretion`. Both are questions where the model keeps looking for rows.

## 7. What it cost

![cost-by-model.svg](cost-by-model.svg)

## 8. Capability under a resource budget

An answer you could not afford is not an answer. These re-read the recorded episodes under a cap;
nothing was re-run.

![budget-by-server-time.svg](budget-by-server-time.svg)

### Under a server-time budget

| Model | ≤10s | ≤20s | ≤40s | ≤80s | no cap |
|---|---:|---:|---:|---:|---:|
| Opus 5 | 14 | 20 | 23 | 30 | **34** |
| Sonnet 5 | 6 | 10 | 11 | 17 | **24** |
| Haiku 4.5 | 4 | 5 | 6 | 7 | **13** |

![budget-by-cost.svg](budget-by-cost.svg)

### Under a token budget

| Model | ≤$0.05 | ≤$0.10 | ≤$0.25 | ≤$0.50 | no cap |
|---|---:|---:|---:|---:|---:|
| Opus 5 | 0 | 0 | 4 | 24 | **34** |
| Sonnet 5 | 0 | 1 | 7 | 21 | **24** |
| Haiku 4.5 | 0 | 4 | 10 | 12 | **13** |

Episodes answered correctly and within the budget, out of 36.

**The two budgets order the models differently.** Under a server-time cap Opus dominates at every
level. Under a tight token cap it is *last* — at ≤$0.10 Haiku lands 4 correct episodes and Opus
none, because Opus's reasoning effort is priced in before its first query runs. The orders converge
by ≤$0.50. Which budget is the real one depends on whether the endpoint or the model is the scarce
resource.

## 9. What this study does not measure

- **No ablation.** One tool condition, so nothing here says what the toolkit is worth. That question
  belongs to [`results-cross_2/`](../results-cross_2/SUMMARY.md).
- **Five of the fourteen controls cannot fire.** `usable` means a control returned rows, and the
  `A-root-term-only` control keys to the *empty* table for all five MONDO categories — the root term
  has no annotations there. For those records "stopped at the root" and "correctly returned nothing"
  are the same table, so the control is silent by construction. Only `hormonesecretion` has a
  non-empty root (2 rows), and that is the one place A fired. Nine of fourteen were usable in every
  arm.
- **One episode hit the deadline.** Sonnet's `rdkg-exact_neurological` attempt 3 was killed at 900s.
  Its server time stopped early and its cost was never reported, so Sonnet's totals above are lower
  bounds.
- **The unmatched wrong answers are unexplained.** 9 of Sonnet's 12 and 19 of Haiku's 23 wrong
  episodes reproduce no control. They are not keyword matching and not root-term-only; what they are
  needs reading the episodes, not the summary.
- **One answer key was corrected after these runs, and all three are re-scored against it.**
  `oard-kg-expand_metabolic` counted every rdkg `has_phenotype` object, so Fabry disease scored 94
  features, one of them a disease. The key now counts only `biolink:PhenotypicFeature` objects, as the
  question asks, giving 93. The episodes are unchanged; `okn-benchmark rescore` re-judged the stored
  answers. Opus gains one attempt (1/3 → 2/3); Sonnet (2/3 → 1/3) and Haiku (2/3 → 0/3) lose them,
  because their exact answers had counted the disease too.
- **No paired baseline.** See §1 — there is nothing on disk to difference this against.

## 10. Reproducing it

```bash
uv run okn-benchmark reference --corpus benchmarks-ontology
uv run okn-benchmark selfcheck --corpus benchmarks-ontology

# --effort high for opus, medium for sonnet, omitted entirely for haiku
uv run okn-benchmark run --corpus benchmarks-ontology --tools all-tools \
    --profile profiles/mcp-okn.local.toml --kg-hint tags \
    --model opus --effort high --repeat 3 \
    --controls controls-ontology --out runs-opus-ontology_2

uv run okn-benchmark report runs-opus-ontology_2 --markdown runs-opus-ontology_2/README.md
```

Then rebuild everything in this folder from the recorded episodes:

```bash
uv run python results-ontology_2/build_stats.py        # every number above
uv run python results-ontology_2/build_budget.py       # the two budget tables
uv run python results-ontology_2/build_comparison.py   # the eight figures
./results-ontology_2/build_png.sh                      # PNG copies at 2x
uv run python results-ontology_2/build_html.py         # this document as HTML
```

Per-record detail for each model is in the generated
[`runs-opus-ontology_2/README.md`](../runs-opus-ontology_2/README.md) and its two siblings.
