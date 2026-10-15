# What the tooling is worth

Three models — Opus 5, Sonnet 5, Haiku 4.5 — answering twelve cross-graph questions over the
Proto-OKN federation through **mcp-okn**, in three tool conditions, three attempts each:
**324 episodes**.

This is the only one of the three studies with an **ablation axis**: the full toolkit with the graph
named, the full toolkit with the graph withheld, and twenty of the twenty-three tools withheld at the
proxy. That is what lets it price the tooling rather than only measure the models. Read it against
[`results-single_2/`](../results-single_2/SUMMARY.md), the single-graph floor, which says what each
model can do when nothing is in the way.

**Removing twenty of the twenty-three tools barely moves accuracy and multiplies endpoint time by up
to 37×.** Under a server-time budget the arms separate completely; under a token budget they are
nearly indistinguishable.

## 1. What was run, and on what

**The server.** mcp-okn from a local checkout — build `3ee9662` plus the ncipidkg guidance rewrite,
since committed as `6d10cc2` — over **stdio**. Tool surface 23 tools.

**One answer key had rotted, and was repaired before anything ran.** `ncipidkg_cross` returned
**0 rows** because upstream moved the ncipidkg predicates from `http://example.org/okn/` to
`https://www.ndexbio.org/vocab/ncipid/`. The prefix was repointed and the repaired key returns 10
rows. All twelve cross keys were re-verified; `ncipidkg_cross` was the only one that had drifted.

**Two prompts were tightened mid-study.** Both `ncipidkg_cross` and `nde_cross` turned out to admit a
second honest reading — see §4. Their prose was rewritten on 2026-09-03. **Every episode in this
document ran against the final corpus**: Sonnet and Haiku ran after the edits, and Opus's twelve
affected records were re-run under `--resume`, which refuses to reuse an episode whose recorded
`prompt.txt` no longer matches. The pre-fix Opus episodes are no longer kept, so the before-and-after
figures quoted in §4 are the record of them.

## 2. Methods

**Corpus.** 12 `.rq` files (`benchmarks-cross/`), all on the `cross` tier. Each joins **two**
knowledge graphs and pairs a prose `#+ summary:` — the prompt given to the agent — with a SPARQL
answer key. The summary states every limit and tie-breaker, so the result set is fully determined by
the prose.

**Server under test.** `mcp-okn`, local checkout, over stdio. Graph catalogue digest
`1d5b7c638b80`, identical across all nine cells.

**The three arms.**

| Arm | Condition | What it removes |
|---|---|---|
| **equipped** | `all-tools`, `--kg-hint tags` | nothing — the baseline |
| **KG not named** | `all-tools`, `--kg-hint none` | the graph names; the agent must find them |
| **ablated** | `all-tools`, `--kg-hint tags`, 20 tools withheld | everything but the query tools |

The twenty withheld names were read out of a recorded condition JSON rather than retyped,
so this ablation regenerates the same `no-20-tools-a5907a` condition digest and the two studies'
ablated arms are the same experiment. It keeps `sparql_query`, `expand_ontology_term`,
`get_valid_contrasts` and `submit_csv` — the last being the harness's answer channel, not a server
capability. The **leak guard** ran on with no exemptions; §7 reports what it caught.

**Agents.** Three attempts per question, driven through `claude -p` 2.1.259–2.1.260, 900s
per-episode deadline, strictly serial. Opus at `high`, Sonnet at `medium`, Haiku at the CLI default
— the same triple the two sibling studies use.

**Ground truth.** Answer keys executed against `https://apps.okn.us/federation/sparql` (QLever); all
12 returned usable rows. Scoring compares at 6 significant digits with a 0.0005 relative tolerance.

**Mean F1** is partial credit per attempt over the answer's **rows** as a multiset: `precision` =
matching rows ÷ rows returned, `recall` = matching rows ÷ rows in the key, `F1 = 2PR/(P+R)`.
Averaged across a question's attempts first, then across questions.

**Four of the 324 episodes hit the 900s deadline** and submitted nothing — Sonnet's `nde_cross`
attempt 3 (KG not named) and `prokn_cross` attempt 1 (ablated), and Haiku's `ncipidkg_cross`
attempt 1 and `nde_cross` attempt 3 (both KG not named). A killed episode's server time stopped early and its cost was never reported, so the
totals in §5 and §8 **understate**, and they understate most in the arms that struggled most; those
rows are marked `≥` in the figures. The remaining 320 all reached the tools and submitted.

## 3. What each arm produced

![outcome-by-model.svg](outcome-by-model.svg)
Records **always** exact — all three attempts — of 12:

| | equipped | KG not named | ablated |
|---|:---:|:---:|:---:|
| **Opus 5** | **12** | 11 | 11 |
| **Sonnet 5** | 8 | 7 | 8 |
| **Haiku 4.5** | 4 | 3 | **0** |

Mean F1:

| | equipped | KG not named | ablated |
|---|:---:|:---:|:---:|
| **Opus 5** | **1.0000** | 0.9722 | 0.9722 |
| **Sonnet 5** | 0.8444 | 0.8778 | 0.8583 |
| **Haiku 4.5** | 0.7750 | 0.6056 | 0.5025 |

**Opus is at ceiling.** 12/12 always-exact equipped, mean F1 1.0000, zero flaky records — every one
of its 36 equipped episodes returned the key exactly. Withholding the graph names costs it one
record; withholding twenty tools costs it one. On this corpus the server's discovery and
join-planning layer buys Opus **no accuracy at all**.

**The ablation is nearly free for the strong models and fatal for the weak one.** Sonnet is flat
(8 → 8, F1 0.8444 → 0.8583). Haiku collapses from 4 always-exact to **0** — not one of its twelve
records survived three ablated attempts, though nine were exact at least once.

**Read Haiku's arms as variance, not effect.** Its flaky counts are 8, 7 and 9 of 12; Sonnet's are
3, 5 and 3; Opus's are 0, 1 and 1. Haiku's "0 always-exact" is a statement about consistency, and
its `ever exact` of 9 is the fairer comparison to Opus's 12. Differences of one or two records
anywhere in the Sonnet or Haiku rows sit well inside that flakiness.

Per-record exact counts, all nine cells:

| Question | O·eq | O·kg | O·abl | S·eq | S·kg | S·abl | H·eq | H·kg | H·abl |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `biobricks-aopwiki` | 3 | 3 | 3 | 3 | 3 | 2 | 1 | 2 | 2 |
| `biomarkerkg` | 3 | 3 | 3 | 2 | 3 | 2 | 2 | 3 | 1 |
| `digcfdekg` | 3 | 2 | 3 | 1 | 2 | 2 | 1 | 2 | 0 |
| `gene-expression-atlas-okn` | 3 | 3 | 3 | 3 | 3 | 3 | 1 | 1 | 1 |
| `ncipidkg` | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 1 | 0 |
| `nde` | 3 | 3 | 3 | 3 | 2 | 3 | 3 | 1 | 2 |
| `oard-kg` | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 3 | 2 |
| `pankgraph` | 3 | 3 | 3 | 0 | 1 | 3 | 2 | 2 | 1 |
| `prokn` | 3 | 3 | 2 | 1 | 2 | 0 | 1 | 0 | 0 |
| `rdkg` | 3 | 3 | 3 | 3 | 3 | 3 | 1 | 0 | 1 |
| `spoke-genelab` | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 2 |
| `spoke-okn` | 3 | 3 | 3 | 3 | 2 | 3 | 3 | 1 | 1 |

`prokn` is the corpus's hardest record — 0/3 for Sonnet ablated and Haiku in two arms — and
`pankgraph` is the one record where Sonnet's ablated arm beats both its tool-equipped arms, 3/3
against 0/3 and 1/3.


### How nearly right the wrong attempts were

![f1-by-model.svg](f1-by-model.svg)

The outcome grid scores an attempt right or wrong; this one grades the wrong ones in five bands, so
a near miss is visible as one.

**Cross-graph misses are not near misses.** Of 75 wrong attempts across the three models, only 5 clear
F1 >= 0.90 and 45 score exactly zero — a failed join usually returns nothing joinable rather than
a slightly wrong table. Opus's two wrong attempts are both hard zeros, with nothing in between.
Contrast the single-graph floor, where most misses are one row off. That difference is the clearest
statement of what the cross-graph task adds: getting the join wrong does not degrade the answer, it
removes it.

## 4. Two records that were wrong about themselves

The two records repaired mid-study are worth reporting in full, because the study's own ablation arm
is what diagnosed them.

Under the **old prompts**, on this build, Opus produced this:

| Record, Opus, old prompt | equipped | KG not named | ablated |
|---|:---:|:---:|:---:|
| `ncipidkg_cross` | 0/3 | 0/3 | **3/3** |
| `nde_cross` | 2/3 | 1/3 | **3/3** |

*(The pre-fix Opus episodes are no longer kept; the figures above are the record of them.)*

**The arm that could not see the server's metadata was the arm that got it right.** With the tools
withheld the agent used only `sparql_query` and `submit_csv`, explored the graph directly, and
matched ground truth. More information made it worse.

The cause was one crosswalk entry. The rebuilt `G2-uniprot-ncipidkg-prokn` recipe widened the
shared-protein count from 1,979 to 2,493 by adding a second leg — a genuine improvement as a join —
but stated that leg as an instruction: *"TWO LEGS, both required:"* `owl:sameAs` … and node-iri … .
The agent followed it. For a question asking for the *participants of specific statements* rather
than *the identifiers two graphs share*, `owl:sameAs` is the wrong route: in ncipidkg it is an alias
table mapping canonical accessions to secondary and obsolete ones. `nde_cross` failed the same way
through `skos:exactMatch` in `ubergraph`, counting datasets whose health condition is recorded under
an *equivalent* term — 8 rows became 55.

Rewriting the server's guidance was necessary but **not sufficient**. The remaining disagreement was
never the server's to settle: Opus's submitted answer was the benchmark's own answer key with
`owl:sameAs?` added, row for row, in order. The two readings differ on a question the prompt never
answered —

| Reading | Which variants count | Participants qualifying |
|---|---|---:|
| the key | recorded under the participant's **own** accession | 73 of 462 |
| the agent | also those reached through the participant's **alias** | +319 |

— and by this corpus's own standard, *when an agent's wrong answer is defensible from the prompt,
the record is wrong, not the agent*. Both prompts were tightened in the corpus, in the question's own
vocabulary, with **no graph names and no query shape given away**. The executable keys were not
touched, and both re-verified identical.

Both records now pass everywhere they are not simply hard:

| Record | O·eq | O·kg | O·abl | S·eq | S·kg | S·abl | H·eq | H·kg | H·abl |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `ncipidkg` | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 1 | 0 |
| `nde` | 3 | 3 | 3 | 3 | 2 | 3 | 3 | 1 | 2 |

Opus recovers to 3/3 in all three arms and reaches them fast — `ncipidkg` in 7 queries and 46s
equipped, `nde` in a single query and 23s. Haiku still fails both when the graph names are withheld.

**The tightened prompts cost the ablated arm nothing.** Opus's ablated arm scores 11 always-exact at
F1 0.9722 under both the old and the new prose — the same count, the same F1 to four decimals. That
was an open question in the previous draft of this document and it is now answered: the rewrites
disambiguated the reading without handing the tool-less agent any of the join.

**One caveat, and it matters.** The reading above — that the server's metadata caused the regression
— rested on Opus's ablated arm being *frozen* across builds, all twelve records scoring identically.
That determinism is a fact about **Opus**, not a general property: Sonnet's ablated arm moved on six
of twelve records across the same change, and Haiku's is flaky on nine of twelve. The attribution in
this section is an Opus result and should be stated as one.

## 5. Where the time goes

![server-time-by-model.svg](server-time-by-model.svg)

Median server seconds per episode:

| | equipped | KG not named | ablated | ablated ÷ equipped |
|---|---:|---:|---:|---:|
| **Opus 5** | 5.2s | 6.1s | 57.3s | **11.0×** |
| **Sonnet 5** | 3.9s | 6.4s | 141.2s | **36.6×** |
| **Haiku 4.5** | 22.8s | 40.2s | 153.5s | 6.7× |

**This is where the toolkit's value actually shows up.** The ablated arm reaches nearly the same
answers — for Opus and Sonnet, the *same* answers — and pays between seven and thirty-seven times
the endpoint time to do it. Sonnet's median ablated episode spends over two minutes inside the
server against under four seconds equipped.

Total server time, all 36 episodes per cell (`≥` where a killed episode stopped the clock early):

| | equipped | KG not named | ablated |
|---|---:|---:|---:|
| **Opus 5** | 620s | 617s | 2,302s |
| **Sonnet 5** | 442s | ≥943s | ≥5,618s |
| **Haiku 4.5** | 2,807s | ≥2,632s | 6,853s |

**14,773s across the ablated arm against 3,869s equipped — a 3.8× tax on the endpoint** for accuracy
that barely changed.

## 6. How much work reached the endpoint

![queries-by-model.svg](queries-by-model.svg)

Queries per episode (mean):

| | equipped | KG not named | ablated |
|---|---:|---:|---:|
| **Opus 5** | 5.6 | 5.1 | 12.3 |
| **Sonnet 5** | 6.7 | 9.0 | 22.1 |
| **Haiku 4.5** | 11.8 | 15.3 | 26.1 |

Every model roughly doubles-to-triples its query count when the schema tools go. Without
`get_schema`, an agent discovers the shape of a graph by
querying it — `SELECT ?p ?o`, `SELECT DISTINCT ?type`, one probe at a time — which is precisely the
work `get_schema` does in one call.

## 7. Which tools were used, and what the guard caught

Equipped, Opus and Sonnet converge on the same four-tool spine — `get_schema`,
`get_join_strategy`, `sparql_query`, `submit_csv` — each used in **36 of 36** episodes. That is the
join-planning tool doing exactly the job this corpus is built around.

**Haiku does not use that spine.** It reaches `get_join_strategy` in only **3 of its 36** equipped
episodes, against 36 of 36 for both stronger models, leaning instead on `describe_kg` (16/36),
`list_kgs` (26/36) and `probe_namespaces` (12/36) — prose descriptions and catalogue lookups where
the others take the join recipe. It also runs more than twice the queries doing it (11.8 per episode
against Opus's 5.6). The tool built for this corpus's exact task is the one the weakest model
largely ignores.

With the names withheld, `list_kgs` joins the spine — 36/36 for Opus and Haiku, 35/36 for Sonnet.
Ablated, the surface collapses to what remains: `sparql_query` in all 108 episodes, `submit_csv` in
107 (the exception is Sonnet's `prokn_cross` attempt that hit the deadline having submitted
nothing), `get_valid_contrasts` in 6 and `expand_ontology_term` in 2.

**The guard redacted a graph name from 328 replies across the ablated arm** — 24 for Opus, 98 for
Sonnet, 206 for Haiku. The distribution is the finding: the weakest model spent by far the most
effort trying to recover what had been taken away, and Haiku's 206 against Opus's 24 tracks its
collapse to 0 always-exact. No submitted answer was touched.

## 8. What it cost

![cost-by-model.svg](cost-by-model.svg)

Total per cell, 36 episodes each:

| | equipped | KG not named | ablated |
|---|---:|---:|---:|
| **Opus 5** | $16.16 | $18.71 | $19.49 |
| **Sonnet 5** | $10.93 | $15.74 | $13.42 |
| **Haiku 4.5** | $7.03 | $7.86 | $10.47 |

**$119.81 for all 324 episodes.** Token cost is the one axis where the ablation is nearly free: the tax the missing tools impose is paid in endpoint
time (§5) and queries (§6), not in tokens, because the extra work is many small queries rather than
long reasoning.

## 9. Capability under a resource budget

An episode counts only if it was correct **and** stayed within the budget. Counts are out of 36.

![budget-panels-by-server-time.svg](budget-panels-by-server-time.svg)

### Under a server-time budget

| Model | Condition | ≤10s | ≤20s | ≤40s | ≤80s | no cap |
|---|---|---:|---:|---:|---:|---:|
| **Opus 5** | all tools · KG named | 25 | 29 | 31 | 35 | **36** |
|  | all tools · KG not named | 19 | 28 | 32 | 33 | **35** |
|  | −20 tools · KG named | 9 | 12 | 12 | 24 | **35** |
| **Sonnet 5** | all tools · KG named | 23 | 25 | 26 | 27 | **28** |
|  | all tools · KG not named | 20 | 23 | 28 | 29 | **30** |
|  | −20 tools · KG named | 0 | 0 | 2 | 12 | **30** |
| **Haiku 4.5** | all tools · KG named | 10 | 11 | 14 | 18 | **23** |
|  | all tools · KG not named | 3 | 7 | 11 | 17 | **19** |
|  | −20 tools · KG named | 2 | 4 | 5 | 6 | **13** |

**Under a ceiling the arms separate completely.** Sonnet's ablated arm matches its equipped arm
uncapped — 30 against 28 — and answers **zero** of them within 20 seconds, against 25 equipped.
Opus's ablated arm gets 9 within 10s against 25. The accuracy the ablated agents recover is real,
and arrives far too late to survive any realistic endpoint budget.

![budget-panels-by-cost.svg](budget-panels-by-cost.svg)

### Under a token budget

| Model | Condition | ≤$0.25 | ≤$0.50 | ≤$1.00 | ≤$1.50 | no cap |
|---|---|---:|---:|---:|---:|---:|
| **Opus 5** | all tools · KG named | 2 | 24 | 36 | 36 | **36** |
|  | all tools · KG not named | 2 | 17 | 33 | 35 | **35** |
|  | −20 tools · KG named | 0 | 22 | 32 | 35 | **35** |
| **Sonnet 5** | all tools · KG named | 12 | 26 | 28 | 28 | **28** |
|  | all tools · KG not named | 3 | 24 | 28 | 30 | **30** |
|  | −20 tools · KG named | 11 | 25 | 29 | 30 | **30** |
| **Haiku 4.5** | all tools · KG named | 19 | 22 | 23 | 23 | **23** |
|  | all tools · KG not named | 14 | 19 | 19 | 19 | **19** |
|  | −20 tools · KG named | 9 | 12 | 13 | 13 | **13** |

Under a *token* budget the three arms are nearly indistinguishable — the same point from the other
side. **A study that priced only tokens would conclude the tools were worth almost nothing.**

### Budget needed to reach half the equipped arm's uncapped score

| Model | Target | Condition | Server budget | vs equipped | Cost budget | vs equipped |
|---|---|---|---:|---:|---:|---:|
| **Opus 5** | 18/36 | all tools · KG named | 4.2s | 1.0× | $0.42 | 1.0× |
|  |  | all tools · KG not named | 6.7s | 1.6× | $0.50 | 1.2× |
|  |  | −20 tools · KG named | 59.1s | **14.1×** | $0.47 | 1.1× |
| **Sonnet 5** | 14/36 | all tools · KG named | 3.1s | 1.0× | $0.26 | 1.0× |
|  |  | all tools · KG not named | 5.1s | 1.6× | $0.31 | 1.2× |
|  |  | −20 tools · KG named | 118.6s | **38.5×** | $0.28 | 1.1× |
| **Haiku 4.5** | 12/36 | all tools · KG named | 26.0s | 1.0× | $0.15 | 1.0× |
|  |  | all tools · KG not named | 40.2s | 1.5× | $0.22 | 1.5× |
|  |  | −20 tools · KG named | 321.4s | **12.3×** | $0.47 | 3.1× |

This is the study's cleanest number. **To reach half of what it manages equipped, the ablated agent
needs 12–38× the server-time budget and 1.1–3.1× the token budget.** The tools buy endpoint
efficiency, and essentially nothing else.

### This budget was applied after the fact

No episode was interrupted at a limit. These tables filter a completed run, so they answer *how many
of these answers were also cheap* — not *how many would survive if the agent knew it was on a
budget*, which is a different experiment.

## 10. What this study does not measure

- **One server, one build.** Nothing here compares mcp-okn against another server, and the
  transport is stdio against a local checkout rather than a deployment.
- **Two prompts were tightened mid-study** (§1). Every episode here ran against the final corpus,
  but the before-and-after in §4 is quoted from episodes that are no longer kept.
- **The ablation is coarse.** Twenty tools removed at once measures the layer, not any single tool.
  It cannot say whether `get_join_strategy` or `get_schema` carried the value.
- **`submit_csv` and `get_valid_contrasts` survived the ablation.** The first is the harness's answer
  channel; the second was kept as query support. A stricter arm would remove the latter.
- **12 questions, 3 attempts.** With flaky counts of 8, 7 and 9, every Haiku comparison and most
  Sonnet ones sit inside run-to-run variance. Only the large effects in §5 and §9 are safe to lean
  on.
- **§4's attribution is an Opus result.** It rests on Opus's ablated arm being frozen across builds.
  Sonnet's moved on six of twelve; Haiku's is flaky on nine. Do not read it as general, and note
  that the runs it was compared against are no longer kept.
- **Four episodes hit the deadline**, so the server-time and cost totals in §5 and §8 are lower
  bounds in three of the nine cells.
- **Ordering is scored.** Every model's `exact` and `ordered_exact` counts are identical in all nine
  cells, so it costs nothing here.
- **Soft errors reached the agent as successes.** `--strict-upstream-errors` was off throughout.
- **Cells ran at different hours** against a shared public endpoint, whose load was not controlled.
  The server-time comparisons in §5 assume it was comparably loaded throughout.

## 11. Reproducing it

```
uv run okn-benchmark reference --corpus benchmarks-cross
uv run okn-benchmark selfcheck --corpus benchmarks-cross     # must score 1.0
uv run okn-benchmark probe --profile profiles/mcp-okn.local.toml

P=profiles/mcp-okn.local.toml
# --effort high for opus, medium for sonnet, omitted entirely for haiku
C=(--corpus benchmarks-cross --tools all-tools --profile $P --model opus --effort high
   --repeat 3 --out runs-opus-cross_2)

uv run okn-benchmark run "${C[@]}" --kg-hint tags        # equipped
uv run okn-benchmark run "${C[@]}" --kg-hint none        # KG not named
uv run okn-benchmark run "${C[@]}" --kg-hint tags \
    --without-tool create_chat_transcript --without-tool create_reproducibility_record \
    --without-tool describe_kg --without-tool find_context_sources \
    --without-tool find_crosswalks --without-tool get_join_strategy \
    --without-tool get_kg_version --without-tool get_query_log --without-tool get_schema \
    --without-tool get_server_info --without-tool get_skipped_queries \
    --without-tool list_crosswalks --without-tool list_kgs --without-tool point_to_s2 \
    --without-tool probe_namespaces --without-tool reset_query_log \
    --without-tool sparql_to_mermaid --without-tool spatial_bridge \
    --without-tool taxon_overlap --without-tool visualize_schema   # ablated
```

`--exclude` cannot be used to re-run a subset into an arm that was recorded without it: the excluded
list is part of a condition's identity, and the harness refuses the mix. Re-running a single record
after editing its prompt needs no flag at all — `--resume` compares the recorded `prompt.txt`
byte for byte and re-runs exactly what changed.

Every cell was verified complete before this document was written — all nine show 36/36 episodes
that reached the tools, with zero blocked:

```
uv run python - <<'PY'
import json, glob
for p in sorted(glob.glob('runs-*-cross_2/conditions/*.json')):
    d = json.load(open(p))
    ok = sum(1 for q in d['questions'] for a in q['attempts'] if not a.get('blocked'))
    tot = sum(1 for q in d['questions'] for a in q['attempts'])
    print(f"{p:<70} {ok}/{tot}")
PY
```

Then rebuild this folder:

```
uv run python results-cross_2/build_stats.py       # every number above, recomputed
uv run python results-cross_2/build_comparison.py  # the seven figures
uv run python results-cross_2/build_budget.py      # the tables in §9
uv run python results-cross_2/build_html.py        # SUMMARY.html
./results-cross_2/build_png.sh                     # PNG copies
```

Every number here is recomputable from `runs-{opus,sonnet,haiku}-cross_2/` — each carries its own
`conditions/*.json`, per-question `ground_truth.{csv,json}` and `summary.csv` — without re-running
an agent.
