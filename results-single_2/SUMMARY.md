# The single-graph floor

Three models — Opus 5, Sonnet 5, Haiku 4.5 — answering twelve single-graph questions over the
Proto-OKN federation through **mcp-okn**, one tool condition, three attempts each: **108 episodes**.

This corpus is the floor the other two studies are read against. Each record asks one question of one
knowledge graph: no cross-graph join, no ontology expansion, no ablation. A model that cannot answer
here has not failed at joins or hierarchies — it has failed at plain SPARQL against a schema it was
handed. That is what makes [`results-cross_2/`](../results-cross_2/SUMMARY.md) and
[`results-ontology_2/`](../results-ontology_2/SUMMARY.md) interpretable: an Opus failure recorded
there is a failure at the harder thing, while Haiku's is not, because Haiku already misses half of
this.

**The three arms do not share one server build.** Sonnet and Haiku were recorded on 2026-09-02;
the Opus arm on 2026-09-04, two commits later. §1 says what that is worth.

[`QUESTIONS.md`](QUESTIONS.md) reads the same episodes question by question.

## 1. What was run, and on what

**The server.** mcp-okn from a local checkout at `~/GitRepositories/mcp-okn`, reached over **stdio**
rather than the deployment. The build probes at 23 tools and 17,413 characters of instructions.

**The arms are not build-identical.** Sonnet and Haiku were recorded on **2026-09-02 against build
`3ee9662`**, under Claude Code 2.1.259. Opus was recorded on **2026-09-04 against `c9e73ea`** — two
commits further on, `6d10cc2` (ncipidkg crosswalk and guidance prose) and a `.gitignore` chore —
under Claude Code 2.1.261.

**That difference is not visible in this corpus.** Opus was run on both builds. Ten of the twelve
records scored identically; `biomarkerkg` went 2/3 → 3/3 and `rdkg` 3/3 → 2/3, cancelling, so records
always exact stayed at 11/12 and mean F1 moved 0.9993 → 0.9972. `ncipidkg_single` — the only record
the changed commit could touch — was identical across both passes down to the tool profile: 3/3, six
queries, one `get_schema`, one `probe_namespaces`, six `sparql_query`, one `submit_csv`. That is the
expected result, since `6d10cc2` edits *cross-graph* join guidance and a single-graph record never
reads it. Ground truth was rebuilt before the second pass and all twelve keys returned the same row
counts, so no answer key moved either. The episodes from the earlier Opus pass are no longer kept.

**Treat the model rankings as robust and small between-arm differences as unattributable.** The
ranking here is not close — 11, 9 and 6 records always exact — and nothing in §3 through §7 turns on
a single-digit-percent gap between one model and another.

**One answer key was repaired before any of this ran.** Rebuilding ground truth showed
`ncipidkg_single` returning **0 rows**: upstream had moved the ncipidkg predicates from
`http://example.org/okn/` to `https://www.ndexbio.org/vocab/ncipid/`, the same defect mcp-okn fixed
for itself in `6e746a4`. The prefix was repointed in `benchmarks-single/ncipidkg_single.rq`, and the
repaired key returns 87 rows. `benchmarks-cross/ncipidkg_cross.rq` carried the same dead prefix and
was repointed the same way. Both repairs restore a key that upstream drift had broken; neither
changes what is being asked. The other eleven single keys were unchanged.

## 2. Methods

**Corpus.** 12 `.rq` files (`benchmarks-single/` in this repo), all on the `single` tier — one per
knowledge graph. Each pairs a prose `#+ summary:` — the prompt given to the agent — with a SPARQL
answer key. The summary states every limit and tie-breaker, so the result set is fully determined by
the prose. It never names the knowledge graph; choosing it is part of the task, though the
`--kg-hint tags` arm used here does supply it.

**Knowledge graphs.** One per question, twelve in all: `biobricks-aopwiki`, `biomarkerkg`,
`digcfdekg`, `gene-expression-atlas-okn`, `ncipidkg`, `nde`, `oard-kg`, `pankgraph`, `prokn`,
`rdkg`, `spoke-genelab`, `spoke-okn`. One record reads a thirteenth: `nde_single` also walks
`rdfs:subClassOf*` in `ubergraph`, because its question counts a disease together with its
subclasses. The prompt says so outright, so no expansion is being inferred.

**Server under test.** `mcp-okn` build `3ee9662`, from a local checkout, over stdio. The probe
recorded **23 tools and 17,413 characters of instructions** at the `all-tools` level.

**One arm only.** The full toolkit with the graph named (`all-tools`, `--kg-hint tags`). There is no
ablation here: withholding tools measures what the tooling is worth, which is a different question.

**Agents.** Three attempts per question, driven through `claude -p` 2.1.252, with a 900s
per-episode deadline. Each model ran at its own reasoning effort — `high` for Opus, `medium` for
Sonnet, and the CLI default for Haiku, which takes no `--effort` flag — the same triple the two
sibling studies use. No episode hit the deadline and none was blocked.

**Ground truth.** Answer keys are executed against the Proto-OKN federation endpoint
(`https://apps.okn.us/federation/sparql`, QLever); the rows they return are the reference. All
twelve keys returned usable rows. Scoring compares at 6 significant digits with a 0.0005 relative
tolerance.

**How mean F1 is calculated.** Partial credit, so a near-miss scores above zero. Per attempt, over
the answer's **rows** as a multiset: `precision` = matching rows ÷ rows returned, `recall` =
matching rows ÷ rows in the key, `F1 = 2PR/(P+R)`. A row matches only if it agrees cell for cell,
with IRIs compared by local name where unambiguous and decimals at 6 significant digits; column
*names* are ignored unless both sides use the same set. The reported figure averages across a
question's attempts first and then across questions, so each question weighs the same.

**Execution.** Strictly serial — timings are meaningless under contention.

## 3. What each attempt produced

![outcome-by-model.svg](outcome-by-model.svg)
| | Opus 5 (high) | Sonnet 5 (medium) | Haiku 4.5 (default) |
|---|:---:|:---:|:---:|
| records always exact, order ignored | **11/12** | 9/12 | 6/12 |
| records always exact **and ordered** | **11/12** | 8/12 | 6/12 |
| records ever exact | **12/12** | **12/12** | 11/12 |
| attempts exact, order ignored | **35/36** | 30/36 | 25/36 |
| attempts exact **and ordered** | **35/36** | 29/36 | 25/36 |
| mean F1 | **0.9972** | 0.9407 | 0.7821 |
| flaky records | 1 | 3 | 5 |
| blocked episodes | 0 | 0 | 0 |

**The ranking is wide and it is not close.** 11, 9 and 6 records always exact; 35, 29 and 25
attempts exact and ordered. Nothing in this study rests on a narrow gap.

**Opus is one record short of a clean floor, and which record it is moves between passes.**
`biomarkerkg` is 3/3 here and `rdkg` 2/3. Opus was also run on the earlier build (§1), where the
pair sat the other way round — `biomarkerkg` 2/3, `rdkg` 3/3 — for the same 11/12 total. Every miss
is a single attempt losing one row: `rdkg` at attempt F1 0.900 (precision 0.900, recall 0.900, one
row of ten), `biomarkerkg` at 0.976 (precision 0.952, perfect recall, two extra rows of forty). So
it is not that one *named* record defeats the strongest model at the highest effort, but that two of
the twelve sit close enough to the boundary that a three-attempt sample cannot say which will slip.

**Sonnet's remaining defect is ordering, and it is nearly closed.** 30 of 36 attempts return the
right rows; 29 return them in the right order. One attempt in thirty-six gets the set right and the
sort wrong, which is why its records-always-exact differs between the two criteria (9 order-ignored,
8 ordered) while Opus's and Haiku's do not. It also reaches `ever exact` 12/12: there is no record it
never once answers.

**Haiku's unreliability is spread thin rather than concentrated.** 6 records always exact but 25 of
36 attempts, and 11 records exact at least once — so it can reach almost every answer and hold
almost none of them. Five records are flaky, the most of any model here, which is the single most
important thing to carry into the other two studies: a Haiku failure recorded there cannot be read
as a failure at joining or at expanding a hierarchy.


### How nearly right the wrong attempts were

![f1-by-model.svg](f1-by-model.svg)

The grid above is binary — an answer one row short and an answer nothing like the key are the same
shade of "wrong rows". This one grades them, in five bands, so a near miss reads as a near miss.

**Near misses are where the stronger models fail, and not where Haiku does.** Of 18 wrong attempts
across the three models, 7 clear F1 >= 0.90 — but they are not spread evenly: Opus's single wrong
attempt is one of them, Sonnet has 4 of 6, and Haiku only 2 of 11. Set against the cross-graph corpus,
where 5 of 75 misses clear 0.90 and 45 are hard zeros, a single-graph miss is far more often a
nearly-right answer than a failed one.

Nothing at all lands in "part right" in any row. On a single-graph question an agent either writes
essentially the right query or writes one that misses wholesale; there is no middle band. Haiku's
mean F1 of 0.78 comes from 5 "mostly wrong" attempts more than from outright blanks, of which it has
4.

## 4. Where the time goes

![server-time-by-model.svg](server-time-by-model.svg)

| | Opus 5 | Sonnet 5 | Haiku 4.5 |
|---|---:|---:|---:|
| total server time | 354s | 938s | 899s |
| median per episode | 5.6s | 4.1s | 9.1s |
| total wall time | 1,853s | 2,349s | 3,107s |

**Endpoint time runs opposite to accuracy.** Haiku spends about twice Opus's server time per median
episode and 2.5× its total, for six records always exact against eleven — reaching the same answers
through more queries rather than better ones. Sonnet's total is the largest of the three despite its
low median, which is a small number of expensive episodes rather than a uniformly slow arm.

These are stdio timings against a local checkout, so they measure this setup rather than the
deployed server, and no accuracy claim in this document rests on them.

## 5. How much work reached the endpoint

![queries-by-model.svg](queries-by-model.svg)

| | Opus 5 | Sonnet 5 | Haiku 4.5 |
|---|---:|---:|---:|
| queries per episode (mean) | 5.6 | 5.4 | 6.8 |
| total tool calls per episode (mean) | 8.3 | 7.8 | 9.8 |
| queries that errored | 0 | 0 | 1 |
| replies carrying an error in the payload | 1 | 12 | 17 |

**Query volume tracks the ranking loosely at best.** Opus runs 67.0 queries per pass, Sonnet 64.3,
Haiku 82.0 — so the weakest model does about 22% more work than the strongest for less than half the
always-exact records. Effort is not what separates them.

**Soft errors do separate them.** These are the replies the server answers `isError=False` while
putting the failure in the body — the agents' own malformed SPARQL. Opus produces 1 across 36
episodes, Sonnet 12, Haiku 17. `--strict-upstream-errors` was **off**, so those replies reached the
agent as successes; a strict rerun would reclassify them and could change the query counts above.

## 6. Which tools were used

Every episode used the same spine: `get_schema` → `sparql_query` → `submit_csv`. Beyond it, of 36
episodes each:

| tool | Opus 5 | Sonnet 5 | Haiku 4.5 |
|---|---:|---:|---:|
| `describe_kg` | 10 | 4 | 5 |
| `probe_namespaces` | 8 | 3 | 19 |
| `get_valid_contrasts` | 3 | 3 | 1 |
| `list_kgs` | — | 1 | 6 |
| `get_join_strategy` | 1 | 1 | — |
| `expand_ontology_term` | — | — | 1 |

Of the 23 tools mcp-okn serves, **eight were touched at all** and three account for nearly every
call. On a single-graph corpus that is expected: routing and crosswalk tools have no work to do when
the graph is named. Both Opus and Sonnet reaching once for
`get_join_strategy` on a corpus with no joins is a misread, not a capability.

## 7. What it cost

![cost-by-model.svg](cost-by-model.svg)

| | Opus 5 | Sonnet 5 | Haiku 4.5 |
|---|---:|---:|---:|
| total | $10.68 | $6.38 | $3.50 |
| median episode | $0.293 | $0.162 | $0.088 |
| cheapest / dearest | $0.088 / $0.473 | $0.052 / $0.421 | $0.042 / $0.328 |

**$20.56 for all 108 episodes.** Opus costs 3.2× Haiku per median episode and returns 35 ordered
attempts against 25 — so on this corpus the extra spend buys ten attempts, which §8 prices.

## 8. Capability under a resource budget

The tables below re-ask the question a deployment actually faces: not *can the model do this*, but
*how many can it still do under a ceiling*. An episode counts only if it was correct **and** stayed
within the budget.

![budget-by-server-time.svg](budget-by-server-time.svg)

### Under a server-time budget

| Model | ≤10s | ≤20s | ≤40s | ≤80s | no cap |
|---|---:|---:|---:|---:|---:|
| Opus 5 | 30 | 32 | 33 | 34 | **35** |
| Sonnet 5 | 20 | 21 | 24 | 26 | **29** |
| Haiku 4.5 | 16 | 19 | 20 | 23 | **25** |

Opus keeps 30 of its 35 correct episodes at a 10-second ceiling; Haiku keeps 16 of 25. These counts
are stdio timings against a local checkout, so they are internally comparable but should not be read
as absolute figures for a deployed server.

![budget-by-cost.svg](budget-by-cost.svg)

### Under a token budget

| Model | ≤$0.05 | ≤$0.10 | ≤$0.25 | ≤$0.50 | no cap |
|---|---:|---:|---:|---:|---:|
| Opus 5 | 0 | 1 | 13 | 35 | **35** |
| Sonnet 5 | 0 | 7 | 24 | 29 | **29** |
| Haiku 4.5 | 3 | 16 | 25 | 25 | **25** |

**The ranking inverts below $0.25.** At a 10-cent ceiling Haiku answers 16 and Opus answers 1 —
Opus's reasoning effort is priced in before its first query runs. Sonnet reaches 24 at $0.25,
overtaking Haiku there; Opus overtakes at $0.50 and wins outright uncapped. Which model is *better*
here is entirely a function of the ceiling, and unlike the server-time table this one is unaffected
by transport.

### This budget was applied after the fact

No episode was interrupted at a limit. These tables filter a completed run, so they answer *how many
of these answers were also cheap* — not *how many would survive if the model knew it was on a
budget*, which is a different experiment and would likely change the strategy the agent chose.

## 9. What this study does not measure

- **One server, but not one build.** Sonnet and Haiku ran against mcp-okn `3ee9662`; Opus against
  `c9e73ea` two days later. §1 shows the difference is not visible in this corpus, but the arms are
  not build-identical and a small between-arm difference cannot be attributed. Nothing here is a
  comparison against another server.
- **Timings are stdio against a local checkout.** §4 measures this setup, not a deployment, and no
  accuracy claim rests on it.
- **One arm.** No ablation, so this says nothing about what the tooling contributes. The counts in
  §6 show most of the toolkit was never called.
- **The graph was named.** `--kg-hint tags` supplies it. Graph *selection* is untested.
- **12 questions, one per graph, 3 attempts.** At n=12 with 3 repeats, a one-record difference is
  one or two episodes. The wide ranking (11 / 9 / 6) is safe; anything finer is not. Haiku's five
  flaky records are the reminder.
- **Soft errors reached the agent as successes.** `--strict-upstream-errors` was off. A strict rerun
  would reclassify 33 replies and could change the query counts in §5.
- **A rotted answer key was repaired before this run.** `ncipidkg_single` was repointed at the
  `ndexbio` namespace after upstream drift left it returning zero rows. The record is worth naming
  because the same prefix had silently died in `benchmarks-cross` too, and would have scored a
  future cross run against nothing.

## 10. Reproducing it

```
uv run okn-benchmark reference --corpus benchmarks-single
uv run okn-benchmark selfcheck --corpus benchmarks-single      # must score 1.0
uv run okn-benchmark probe --profile profiles/mcp-okn.local.toml

uv run okn-benchmark run --corpus benchmarks-single \
    --profile profiles/mcp-okn.local.toml \
    --tools all-tools --kg-hint tags \
    --model opus --effort high --repeat 3 --out runs-opus-single_2
```

Repeat the final command with `--model sonnet --effort medium` and `--model haiku` into
`runs-sonnet-single_2` and `runs-haiku-single_2`. Then rebuild this folder:

```
uv run python results-single_2/build_comparison.py    # the seven figures
uv run python results-single_2/build_budget.py        # the tables in §8
uv run python results-single_2/build_html.py          # SUMMARY.html, QUESTIONS.html
./results-single_2/build_png.sh                       # PNG copies of the figures
```

`profiles/mcp-okn.local.toml` points at a checkout; the build it serves is whatever that checkout is
at, so `get_server_info` is what makes a run attributable. This one is `3ee9662`.

Each runs root carries its own `conditions/*.json` (the settings and the aggregate),
`ground_truth.csv` and `ground_truth.json` per question, and `summary.csv`. Every number in this
document is recomputable from those files without re-running an agent.
