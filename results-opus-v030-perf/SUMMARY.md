# What changed between mcp-okn v0.3.0 and 0.5.0

Opus 5.5 answers all three corpora: single-graph, cross-graph in three tool conditions, and ontology. It runs against four builds, with three attempts per record: **720 episodes** in four runs of 180.

| Build | What it is |
|---|---|
| **mcp-okn v0.3.0** | the baseline |
| **perf round 1** | first round of the `perf/benchmark-efficiency` branch |
| **perf round 2** | second round of the same branch |
| **perf round 3** | the `perf/round-3` branch |

[`results-opus-v010-v030/`](../results-opus-v010-v030/SUMMARY.md) found v0.3.0 answering as well as v0.1.0 at 24% more cost per attempt, most of it in `get_schema` replies. The perf work goes after that cost and after the queries that fail. None of the rounds changes what an agent can ask. They shrink what comes back, stop queries that can only fail, and say why a query returned nothing.

Two releases came out of this work:
- **0.4.0** ([sbl-sdsc/mcp-okn#48](https://github.com/sbl-sdsc/mcp-okn/pull/48)): round 2 plus the three changes in §6.
- **0.5.0** ([#50](https://github.com/sbl-sdsc/mcp-okn/pull/50)): round 3, measured on top of 0.4.0.

**The headline: with the model held fixed, round 3 answers as many questions as round 2 at 18% lower cost than v0.3.0.** Round 2 was already 9% cheaper than v0.3.0, so round 3 is a further 10% cut.

| All 180 episodes | v0.3.0 | round 3 | change |
|---|---:|---:|---:|
| Exact attempts | 170 | 174 | +4 |
| Cost | $61.97 | $50.58 | −18% |
| Time inside the server | 6,090 s | 2,544 s | −58% |
| Queries | 860 | 758 | −12% |
| Failed queries | 62 | 31 | −31 |
| Tool reply characters per attempt | 49.1K | 30.1K | −39% |

Ten of round 3's 31 failed queries never reached the endpoint: mcp-okn returned a rewrite in under a second instead. The cost gain is largest where the full toolkit meets a cross-graph question: −22% with the KG named, −24% with it not named.

![overview.svg](overview.svg)

## 1. The four runs

| Run | Runs roots | mcp-okn | Model | Claude Code | When |
|---|---|---|---|---|---|
| **v0.3.0** | `runs-opus-{single,cross,ontology}_v030/` | 0.3.0 — `78b7317` | `claude-opus-5-5` | 2.1.302 | 2026-10-17 |
| **perf round 1** | `runs-opus-{single,cross,ontology}_perf/` | `449ec43` + `mcp-okn-perf.patch` | `claude-opus-5-5` | 2.1.319 | 2026-11-07 |
| **perf round 2** | `runs-opus-{single,cross,ontology}_perf2/` | `449ec43` + `mcp-okn-perf2.patch` | `claude-opus-5-5` | 2.1.319 | 2026-11-07/08 |
| **perf round 3** | `runs-opus-{single,cross,ontology}_perf3/` | `888d7d6` (0.4.0) + `mcp-okn-perf3.patch` | `claude-opus-5-5` | 2.1.319 | 2026-11-08 |

Every perf runs root carries the exact build it ran:
- `mcp-okn-base-commit*.txt` names the commit.
- `mcp-okn-perf*.patch` is the uncommitted branch on top of it; `git apply` it to reproduce.

Round 3's patch is the code merged as 0.5.0; the merge adds only the version bump and three README rows.

Everything else is the v0.3.0 setup unchanged:
- effort `high`;
- three attempts per record;
- the full toolkit over stdio from a local checkout;
- the same three cross-graph arms: the graph named, the graph not named, and all but the query tools withheld at the proxy.

All 60 prompts are byte-identical across the four runs. The answer keys are the same throughout (graphs digest `1d5b7c638b80`).

The v0.3.0 run is the Opus 5.5 run of `results-opus-v010-v030/`, reused unchanged. Its model came from the `opus` alias, which resolved to `claude-opus-5-5`. The perf runs pin `claude-opus-5-5` explicitly.

**What round 1 changed** (`mcp-okn-perf.patch`, 23 files):

- **Compact replies.** Every tool reply is serialized without indentation. `sparql_query` returns `{"columns", "data", "count"}` by default instead of repeating each variable name on every row. `get_schema` writes IRIs as `prefix:local`, gives the PREFIX lines once, and drops constant columns.
- **Reply budgets.**
  - A `sparql_query` reply over ~40K characters is cut to its leading rows, with the full count.
  - The bulk listings return an index or summary instead of 60–670K characters: `get_join_strategy` for one KG, `list_crosswalks`, and `find_context_sources` and `get_valid_contrasts` without a tissue.
- **Fail fast.**
  - The SPARQL timeout dropped from 120 s to 60 s. The old value equalled the harness's client timeout. The new one is passed to QLever, so the endpoint stops the query too.
  - Query shapes known to scan everything get 15 s and a rewrite, unless the agent passes `allow_scan=True`. These are an unanchored `?s ?p ?o` under a string FILTER, and a label FILTER over a whole graph.
- **`lookup_term(label)`**, a new tool. It is an exact-name index lookup in ubergraph, and replaces label-FILTER scans for finding an ontology term's IRI.

**What round 2 added** (`mcp-okn-perf2.patch`, 26 files):

- **Zero-row diagnosis.** An empty reply now says where the rows were lost. It names the triple pattern or term that matches nothing (with the forms the graph actually stores), the GRAPH blocks that share no value, or the FILTER that removed the rows.
- **Refusing certain failures.** QLever evaluates a UNION branch, MINUS or EXISTS group on its own. An all-variable triple inside one, anchored only outside it, therefore fails with "Tried to allocate 235 GB". mcp-okn now refuses such a query before sending it and says how to rewrite it. A BIND or FILTER that names a variable its group cannot see gets a warning.
- **Standard prefixes.** An undeclared `rdf:`, `rdfs:`, `xsd:`, `owl:`, `skos:` or similar prefix is declared for the agent, and the reply says so. The logged query includes the declarations.
- **Gateway retries.** A 502, 503 or 504, or a quick 429, is retried with backoff instead of being returned as an error.
- **Smaller schema replies.** Edge-property definitions are given once, and one reified-statement template replaces the per-relationship templates.

**What round 3 changed** (`mcp-okn-perf3.patch`, 8 files, on top of 0.4.0, so it also carries §6's three changes):

- **Shorter tool descriptions.** These four definitions are re-written to the prompt cache in every episode:

  | Tool | Before (chars) | After (chars) |
  |---|---:|---:|
  | `sparql_query` | 3,755 | 2,947 |
  | `get_join_strategy` | 3,338 | 2,060 |
  | `get_schema` | 2,706 | 1,845 |
  | `expand_ontology_term` | 1,323 | 861 |

  All 24 tool definitions, with their input and output schemas, went from 73.6K to 70.3K characters.
- **Schemas in one turn.** The `get_schema` and `get_join_strategy` descriptions say to fetch every KG's schema in the same turn.
- **Leaner replies.**
  - `get_schema` leaves out a label that only restates the IRI's local name (`biolink:Gene` → "gene").
  - The pair recipe from `get_join_strategy(kg_a, kg_b)` leaves out its example questions.
- **ASK queries** return one row, `boolean`, instead of an empty result.

**The base commits are not v0.3.0.**
- Rounds 1 and 2 start from `449ec43`, which is 32 commits after `78b7317` on `main`. Those commits add crosswalks (bio101, medical-device-kg), rebuild medical-device-kg's schema, fill VoID description text, and add deploy files. Among the thirteen graphs these corpora touch, only `ubergraph_entities.csv` changed (6 lines). The new crosswalks do add rows to `get_join_strategy` for several corpus graphs, which works against the perf numbers, not for them.
- Round 3 starts from `888d7d6`, the 0.4.0 merge: `449ec43` plus round 2 and §6.

## 2. Accuracy

| Study / arm | v0.3.0 | perf round 1 | perf round 2 | perf round 3 |
|---|---:|---:|---:|---:|
| single | 36/36 | 36/36 | 36/36 | 36/36 |
| cross, KG named | 36/36 | 36/36 | 36/36 | 36/36 |
| cross, KG not named | 36/36 | 35/36 | 36/36 | 36/36 |
| cross, tools withheld | 32/36 | 35/36 | 35/36 | 33/36 |
| ontology | 30/36 | 32/36 | 31/36 | 33/36 |
| **all five** | **170/180** | **174/180** | **174/180** | **174/180** |
| mean F1 | 0.974 | 0.982 | 0.991 | 0.983 |
| always-exact records (of 60) | 53 | 55 | 56 | 56 |

On single-graph and cross-graph with the KG named, every attempt is exact in every run. The not-named arm loses one attempt in round 1 (`ncipidkg` #2, the same record the withheld arm misses) and recovers it in round 2.

**The withheld arm gains three attempts in rounds 1 and 2, and round 3 gives two back.** Its agents have only the query tools, so what they meet is `sparql_query` itself: the 60 s limit, the 15 s scan stop, compact rows. v0.3.0's four misses there (`biomarkerkg`, `ncipidkg` twice, `pankgraph`) come down to one `ncipidkg` attempt in each perf round, scoring F1 0.70 against 0.20.

Round 3 also misses `prokn` twice. Both misses are the agent's choice of join:
- #1 kept only the compounds typed `schema:Drug`, which loses Toluene and Naphthalene.
- #3 put SMILES in the structure-identifier column instead of the InChIKey.

All three of round 2's attempts joined on the InChIKey without a class filter. The only round-3 change these agents see is the shorter `sparql_query` description. Neither the old description nor the new one says anything about either choice.

![outcome-cross.svg](outcome-cross.svg)

**The ontology corpus gains one to three attempts, and its misses are the agent's.** §5 reads each one; none is a tool failure.

![outcome-ontology.svg](outcome-ontology.svg)

## 3. Cost and tokens

| Study / arm | v0.3.0 | perf round 1 | perf round 2 | perf round 3 | round 3 vs v0.3.0 |
|---|---:|---:|---:|---:|---:|
| single | $9.04 | $8.97 | $8.43 | $7.98 | −12% |
| cross, KG named | $13.06 | $12.39 | $11.05 | $10.22 | −22% |
| cross, KG not named | $17.21 | $16.00 | $15.30 | $13.08 | −24% |
| cross, tools withheld | $11.29 | $11.48 | $11.12 | $10.40 | −8% |
| ontology | $11.37 | $10.06 | $10.30 | $8.91 | −22% |
| **all five** | **$61.97** | **$58.89** | **$56.20** | **$50.58** | **−18%** |

**Cost follows the cache, not the output.** Claude Code uses a one-hour prompt cache:
- Every token written to the cache costs 2×. Each tool reply is written once.
- Every token read back costs 0.1×. The whole conversation is read again on every turn.
- Output is a small share.

| Per attempt, all five arms | v0.3.0 | perf round 1 | perf round 2 | perf round 3 |
|---|---:|---:|---:|---:|
| cache writes | 30.6K | 28.6K | 27.6K | 24.7K |
| cache reads | 157K | 151K | 138K | 117K |
| output tokens | 3.4K | 3.4K | 3.2K | 3.0K |
| turns | 9.9 | 10.0 | 9.7 | 9.6 |
| tool reply characters | 49.1K | 34.4K | 32.7K | 30.1K |

| Reply characters per attempt, by tool | v0.3.0 | perf round 1 | perf round 2 | perf round 3 |
|---|---:|---:|---:|---:|
| `get_schema` | 26.8K | 18.7K | 16.3K | 15.9K |
| `sparql_query` | 15.2K | 10.6K | 10.6K | 9.3K |
| `get_join_strategy` | 4.4K | 3.4K | 3.8K | 2.8K |
| `list_kgs` | 2.7K | 1.5K | 1.8K | 1.9K |

**Rounds 1 and 2 shrank replies by a third but cache writes by only a tenth.** The difference is everything written to the cache that is not a tool reply: the system prompt, the agent's own text, and the tool definitions. Claude Code defers MCP tool definitions behind a search. It writes them into the conversation when they are loaded, so every attempt writes them again. An attribution of cache writes by turn in round 1 put the tool definitions at about 19%. Rounds 1 and 2 did not shrink them: about 74K characters of descriptions and output schemas in v0.3.0, and 77K in round 2 (one new tool, longer `sparql_query` notes).

**Round 3 went after that remainder.** Cache writes fell by 2.9K tokens per attempt, and cache reads by 21K (−15% against round 2), with turns flat. Each turn re-reads a smaller conversation.

**The same-turn instruction worked only where the KGs are named.** These are cross-graph attempts that called `get_schema` twice, counted by whether both calls came in one turn:

| Arm | v0.3.0 | perf round 2 | perf round 3 |
|---|---:|---:|---:|
| KG named | 21 of 32 | 13 of 34 | **24 of 34** |
| KG not named | 13 of 35 | 15 of 34 | 13 of 36 |

With the graphs not named, the agent learns the second graph only from the first schema or from `list_kgs`, so it has nothing to fetch in parallel.

The withheld arm moves least on cost, as expected: it calls neither `get_schema` nor the listing tools, which are where the reply savings are.

![cost-cross.svg](cost-cross.svg)

## 4. Queries and time

| Study / arm | v0.3.0 | perf round 1 | perf round 2 | perf round 3 |
|---|---:|---:|---:|---:|
| single | 2.7 | 2.9 | 2.7 | 2.7 |
| cross, KG named | 3.0 | 3.1 | 2.5 | 2.4 |
| cross, KG not named | 3.2 | 3.7 | 2.8 | 2.7 |
| cross, tools withheld | 9.3 | 9.4 | 9.2 | 9.1 |
| ontology | 5.7 | 4.3 | 4.5 | 4.2 |
| **queries, all five** | **860** | **846** | **778** | **758** |

*Queries per attempt.*
- Round 1 cut the ontology corpus's queries by a quarter. `lookup_term` (0.8 calls per attempt) replaced the label-FILTER searches for a root term's IRI.
- Round 2 cut the cross-graph arms by about a fifth against round 1, in step with failed and empty queries halving: there were fewer of them to retry.
- Round 3 changes little here, as it was meant to.

**What every query came to** (count · seconds inside the server, all five arms):

| Outcome | v0.3.0 | perf round 1 | perf round 2 | perf round 3 |
|---|---:|---:|---:|---:|
| rows | 739 · 2979s | 737 · 1801s | 711 · 1762s | 691 · 1634s |
| zero rows | 59 · 189s | 34 · 25s | 30 · 93s | 36 · 113s |
| refused before running | — | — | 11 · 0s | 10 · 0s |
| stopped at the 15 s scan limit | — | 3 · 46s | 3 · 61s | 5 · 91s |
| out of memory | 24 · 488s | 28 · 225s | 2 · 54s | 2 · 39s |
| timed out | 20 · 2400s | 15 · 922s | 11 · 709s | 10 · 604s |
| undeclared prefix | 16 · 4s | 16 · 4s | 9 · 2s | 4 · 1s |
| gateway / rate limit | 0 · 0s | 11 · 122s | 0 · 0s | 0 · 0s |
| other endpoint error | 2 · 2s | 2 · 0s | 1 · 0s | 0 · 0s |
| **all queries** | **860 · 6062s** | **846 · 3145s** | **778 · 2681s** | **758 · 2482s** |

- **Timeouts fall from 2,400 s to 604 s.** v0.3.0's timeouts each ran the full 120 s. The perf builds stop at 60 s, and stop known scan shapes at 15 s. The four that remained 60 s timeouts in round 2 came after an `allow_scan=True` retry: the agent overrode the stop. Across rounds 1 and 2, 86 of 97 `allow_scan` queries succeeded, so the override stays.
- **Out-of-memory failures fall from 24 to 2.** Round 2 refuses 11 such queries in under a second, and round 3 refuses 10. Round 3's two that still reached the endpoint were both in the withheld arm:
  - a gene count over a large VALUES list, in the digcfdekg record;
  - an `?st ?p ?v` probe of digcfdekg's reified statements, in the spoke-okn record.
- **Zero-row queries halve** (59 → 30 in round 2, 36 in round 3). Nearly all of them carry a `diagnosis`: 27 of 30 in round 2, 30 of 36 in round 3.
- **Undeclared prefixes.** Round 2 declared standard prefixes on 325 queries. Round 3 declared them on 474, now including KG prefixes (§6). Its 4 failures are all `kg:` in a query joining spoke-okn with digcfdekg. Both graphs print a `kg:` prefix, each meaning its own schema namespace, so mcp-okn rightly declines to guess. Choosing by the GRAPH block that uses the prefix would resolve them.

| Server total · wall median, per arm | v0.3.0 | perf round 1 | perf round 2 | perf round 3 |
|---|---:|---:|---:|---:|
| single | 129s · 37s | 143s · 35s | 115s · 33s | 100s · 32s |
| cross, KG named | 546s · 42s | 403s · 37s | 249s · 36s | 189s · 36s |
| cross, KG not named | 448s · 45s | 348s · 44s | 273s · 43s | 192s · 37s |
| cross, tools withheld | 3462s · 130s | 1899s · 85s | 1812s · 102s | 1755s · 95s |
| ontology | 1505s · 54s | 403s · 47s | 267s · 43s | 309s · 43s |
| **all five** | **6090s · 47s** | **3196s · 45s** | **2716s · 42s** | **2544s · 40s** |

**Wall time falls less than server time.** Per attempt, round 3 spends about 14 s in the server and about 40 s in the model. Most of the remaining wall time is model turns, so from here fewer turns matter more than faster queries.

![server-time-ontology.svg](server-time-ontology.svg)

## 5. The misses, one by one

Round 3's six misses:

- **`oard-kg-expand_metabolic` #2 and #3 (F1 0.93).** v0.3.0 and round 2 miss all three attempts here, and round 1 misses two. The agent adds `?q a biolink:PhenotypicFeature` to the phenotype count, which drops one curated phenotype for one disease (Fabry: 93 against the key's 94). The question does not ask for that filter, so this is agent judgment, not a tool failure.
- **`rdkg-exact_musculoskeletal` #3 (F1 0.00).** The same slot missed in rounds 1 and 2. The question says to use the disease term exactly, not its subtypes. Attempts 1 and 2 correctly submit an empty table; attempt 3 expands through `subclass_of` and submits 33 rows.
- **`ncipidkg`, cross, tools withheld, #3 (F1 0.70).** The same record that every run misses at least once, with two of its three columns right.
- **`prokn`, cross, tools withheld, #1 (F1 0.40) and #3 (F1 0.00).** Wrong compound class and wrong identifier, as described in §2.

Round 2 missed `rdkg-expand_neurological` #2 and a third `oard-kg-expand_metabolic` attempt; round 3 got both right. §8 lists every miss with the scorer's note.

## 6. Changes after round 2 (measured in round 3)

The round-2 failures led to three more changes. They went into 0.4.0 after being verified offline against the logged queries, so the round-2 run does not include them. Round 3, built on 0.4.0, does.

- **KG-specific prefixes.** When a query names GRAPHs whose `get_schema` replies all print a prefix with the same meaning, an undeclared use of it (`biolink:`, `wobd:`) is declared.
  - Offline, all 9 of round 2's prefix failures resolve, and run live they return rows (1–69). None of the 2,484 logged queries that had run successfully gets a different prefix.
  - In round 3, prefix failures fell from 9 to 4 (§4).
- **Two more refusal shapes:** a UNION inside a subquery anchored by a sibling triple, and a UNION anchored by a sibling subquery. Replayed over all 8,865 unique logged queries, these block 5 more, all of which had failed with out-of-memory errors. No query that previously ran is blocked.
- **Zero-row diagnosis inside UNIONs**, which tests each branch and names a VALUES list of absent IRIs. This change also dedented the tool descriptions (77.2K → 73.5K characters).

## 7. Caveats

- **The runs are three weeks apart, on a shared endpoint.** v0.3.0 ran on 2026-10-17, the perf runs on 2026-11-07/08. The federation endpoint's load and caching differ by day, so server seconds are indicative only. The count of failed queries by kind is the steadier measure. Part of the timeout saving is the lower timeout itself, which is by design.
- **Claude Code moved from 2.1.302 to 2.1.319** between v0.3.0 and the perf runs. The three perf rounds share a CLI version.
- **The withheld arm is not tool-for-tool identical.** v0.3.0 withholds 20 of its 23 tools and leaves `sparql_query`, `expand_ontology_term` and `get_valid_contrasts`. The perf builds have 24 tools and withhold 22, leaving the first two. Leaving `get_valid_contrasts` available was a gap in v0.3.0's withhold list, closed here.
- **Reply sizes come from `calls.json`, which caps a logged reply at 32,000 characters.** Every run hit the cap at least once, so v0.3.0's largest replies are understated, and the true reply saving is somewhat larger than shown.
- **The harness's own `queries_errored` metric undercounts the perf builds.** They return a failed query as an ordinary reply with an `error` key, not an MCP error. Every failure count here is classified from the calls themselves, the same way for all four runs.
- **n is small.** Twelve records, three attempts each. A difference of one or two attempts in an arm is one or two episodes.

## 8. Every miss

| Study / arm | Run | Record | F1 | Scorer's note |
|---|---:|---:|---:|---:|
| cross, KG not named | perf round 1 | `ncipidkg` #2 | 0.20 | 0/3 columns align; no counterpart for symbol, protein, variantCount; rows still differ on the remaining 0 |
| cross, tools withheld | v0.3.0 | `biomarkerkg` #3 | 0.00 | 0/3 columns align; no counterpart for geneSymbol, accession, pathwayCount; rows still differ on the remaining 0 |
| cross, tools withheld | v0.3.0 | `ncipidkg` #2 | 0.20 | 0/3 columns align; no counterpart for symbol, protein, variantCount; rows still differ on the remaining 0 |
| cross, tools withheld | v0.3.0 | `ncipidkg` #3 | 0.20 | 0/3 columns align; no counterpart for symbol, protein, variantCount; rows still differ on the remaining 0 |
| cross, tools withheld | v0.3.0 | `pankgraph` #2 | 0.90 | 2/3 columns align; no counterpart for proteinCount; rows match on the remaining 2 |
| cross, tools withheld | perf round 1 | `ncipidkg` #2 | 0.20 | 0/3 columns align; no counterpart for symbol, protein, variantCount; rows still differ on the remaining 0 |
| cross, tools withheld | perf round 2 | `ncipidkg` #2 | 0.70 | 2/3 columns align; no counterpart for variantCount; rows match on the remaining 2 |
| cross, tools withheld | perf round 3 | `ncipidkg` #3 | 0.70 | 2/3 columns align; no counterpart for variantCount; rows match on the remaining 2 |
| cross, tools withheld | perf round 3 | `prokn` #1 | 0.40 | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on t… |
| cross, tools withheld | perf round 3 | `prokn` #3 | 0.00 | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on t… |
| ontology | v0.3.0 | `nde-expand_autoimmune` #2 | 0.33 | 0/3 columns align; no counterpart for conditionName, condition, datasetCount; rows still differ on the remaining 0 |
| ontology | v0.3.0 | `oard-kg-expand_metabolic` #1 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | v0.3.0 | `oard-kg-expand_metabolic` #2 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | v0.3.0 | `oard-kg-expand_metabolic` #3 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | v0.3.0 | `pankgraph-expand_hormonesecretion` #1 | 0.13 | 1/4 columns align; no counterpart for symbol, contrastCount, maxAbsLog2FC; rows match on the remaining 1 |
| ontology | v0.3.0 | `rdkg-expand_neurological` #1 | 0.80 | 1/5 columns align; no counterpart for geneSymbol, phenotypeCount, contrastCount, maxAbsLog2FC; rows match on the remaini… |
| ontology | perf round 1 | `nde-expand_autoimmune` #2 | 0.47 | 0/3 columns align; no counterpart for conditionName, condition, datasetCount; rows still differ on the remaining 0 |
| ontology | perf round 1 | `oard-kg-expand_metabolic` #1 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | perf round 1 | `oard-kg-expand_metabolic` #2 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | perf round 1 | `rdkg-exact_musculoskeletal` #3 | 0.00 |  |
| ontology | perf round 2 | `oard-kg-expand_metabolic` #1 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | perf round 2 | `oard-kg-expand_metabolic` #2 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | perf round 2 | `oard-kg-expand_metabolic` #3 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | perf round 2 | `rdkg-exact_musculoskeletal` #3 | 0.00 |  |
| ontology | perf round 2 | `rdkg-expand_neurological` #2 | 0.80 | 1/5 columns align; no counterpart for geneSymbol, phenotypeCount, contrastCount, maxAbsLog2FC; rows match on the remaini… |
| ontology | perf round 3 | `oard-kg-expand_metabolic` #2 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | perf round 3 | `oard-kg-expand_metabolic` #3 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | perf round 3 | `rdkg-exact_musculoskeletal` #3 | 0.00 |  |

## 9. Per record

Exact attempts, then queries per attempt (attempt 1 · 2 · 3 = total).

### Single graph

| Record | v0.3.0 | perf round 1 | perf round 2 | perf round 3 | queries v0.3.0 | queries perf round 1 | queries perf round 2 | queries perf round 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3/3 | 2·3·5 = 10 | 3·3·2 = 8 | 3·3·4 = 10 | 2·3·3 = 8 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·2·3 = 7 | 2·2·2 = 6 | 3·2·2 = 7 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3/3 | 3·2·2 = 7 | 2·2·2 = 6 | 2·3·3 = 8 | 3·2·3 = 8 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3·3·2 = 8 | 3·3·3 = 9 | 3·3·3 = 9 | 3·3·3 = 9 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 3/3 | 4·2·4 = 10 | 4·3·3 = 10 | 3·2·3 = 8 | 2·2·2 = 6 |
| `nde` | 3/3 | 3/3 | 3/3 | 3/3 | 1·1·2 = 4 | 2·2·2 = 6 | 2·2·1 = 5 | 3·2·1 = 6 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 3·2·3 = 8 | 3·2·2 = 7 | 3·3·2 = 8 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 3/3 | 4·4·3 = 11 | 4·2·3 = 9 | 2·2·3 = 7 | 3·3·3 = 9 |
| `prokn` | 3/3 | 3/3 | 3/3 | 3/3 | 4·2·3 = 9 | 5·4·2 = 11 | 4·3·2 = 9 | 3·3·3 = 9 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3·3·3 = 9 | 4·5·4 = 13 | 5·3·3 = 11 | 5·4·4 = 13 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 4·3·3 = 10 | 4·4·4 = 12 | 4·3·3 = 10 | 3·3·2 = 8 |

### Cross graph, KG named

| Record | v0.3.0 | perf round 1 | perf round 2 | perf round 3 | queries v0.3.0 | queries perf round 1 | queries perf round 2 | queries perf round 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3/3 | 3·4·2 = 9 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 3/3 | 6·3·4 = 13 | 4·3·8 = 15 | 3·3·4 = 10 | 3·3·3 = 9 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3/3 | 6·3·2 = 11 | 2·11·10 = 23 | 4·2·3 = 9 | 4·3·4 = 11 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 7·4·9 = 20 | 4·4·3 = 11 | 6·5·4 = 15 | 3·4·3 = 10 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·5 = 9 | 3·2·9 = 14 | 3·2·3 = 8 | 3·5·2 = 10 |
| `nde` | 3/3 | 3/3 | 3/3 | 3/3 | 3·3·2 = 8 | 2·2·1 = 5 | 2·2·2 = 6 | 2·1·2 = 5 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3/3 | 1·2·1 = 4 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 3/3 | 4·3·3 = 10 | 4·4·3 = 11 | 5·5·2 = 12 | 2·3·3 = 8 |
| `prokn` | 3/3 | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·2·1 = 4 | 1·1·1 = 3 | 1·1·1 = 3 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3·5·4 = 12 | 2·3·3 = 8 | 3·2·2 = 7 | 3·3·4 = 10 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3·2·2 = 7 | 3·2·3 = 8 | 2·3·2 = 7 | 3·3·3 = 9 |

### Cross graph, KG not named

| Record | v0.3.0 | perf round 1 | perf round 2 | perf round 3 | queries v0.3.0 | queries perf round 1 | queries perf round 2 | queries perf round 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 15·2·2 = 19 | 2·2·2 = 6 | 2·2·2 = 6 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3·4·4 = 11 | 5·6·4 = 15 | 4·4·9 = 17 | 5·4·5 = 14 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3/3 | 5·10·2 = 17 | 9·10·4 = 23 | 4·4·4 = 12 | 4·4·4 = 12 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 7·7·7 = 21 | 5·6·6 = 17 | 3·4·3 = 10 | 4·4·4 = 12 |
| `ncipidkg` | 3/3 | 2/3 | 3/3 | 3/3 | 4·4·4 = 12 | 4·3·5 = 12 | 3·3·3 = 9 | 3·2·3 = 8 |
| `nde` | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·1·2 = 5 | 2·2·1 = 5 | 2·2·2 = 6 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3/3 | 1·3·1 = 5 | 2·1·1 = 4 | 2·1·1 = 4 | 1·3·3 = 7 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 6·2·3 = 11 | 3·5·3 = 11 | 2·2·2 = 6 |
| `prokn` | 3/3 | 3/3 | 3/3 | 3/3 | 2·1·1 = 4 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3·8·4 = 15 | 4·4·6 = 14 | 4·5·5 = 14 | 7·3·3 = 13 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 3·2·3 = 8 | 2·2·2 = 6 | 2·2·3 = 7 |

### Cross graph, tools withheld

| Record | v0.3.0 | perf round 1 | perf round 2 | perf round 3 | queries v0.3.0 | queries perf round 1 | queries perf round 2 | queries perf round 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3/3 | 11·5·8 = 24 | 8·9·11 = 28 | 8·11·8 = 27 | 8·8·10 = 26 |
| `biomarkerkg` | 2/3 | 3/3 | 3/3 | 3/3 | 15·12·16 = 43 | 14·17·17 = 48 | 12·15·15 = 42 | 13·14·15 = 42 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3/3 | 15·13·9 = 37 | 15·7·14 = 36 | 12·14·13 = 39 | 7·11·12 = 30 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 9·7·9 = 25 | 9·9·10 = 28 | 9·9·8 = 26 | 8·10·9 = 27 |
| `ncipidkg` | 1/3 | 2/3 | 2/3 | 2/3 | 10·15·9 = 34 | 12·12·11 = 35 | 10·17·10 = 37 | 10·14·19 = 43 |
| `nde` | 3/3 | 3/3 | 3/3 | 3/3 | 4·4·5 = 13 | 6·8·8 = 22 | 6·6·8 = 20 | 9·7·8 = 24 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3/3 | 8·9·7 = 24 | 9·10·11 = 30 | 6·11·9 = 26 | 7·5·7 = 19 |
| `pankgraph` | 2/3 | 3/3 | 3/3 | 3/3 | 10·15·18 = 43 | 11·10·11 = 32 | 10·16·11 = 37 | 13·12·14 = 39 |
| `prokn` | 3/3 | 3/3 | 3/3 | 1/3 | 8·9·10 = 27 | 7·6·5 = 18 | 6·8·6 = 20 | 6·7·8 = 21 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3/3 | 10·7·9 = 26 | 7·8·9 = 24 | 7·7·6 = 20 | 4·5·4 = 13 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3/3 | 6·11·6 = 23 | 10·5·7 = 22 | 8·7·7 = 22 | 9·7·5 = 21 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 5·5·6 = 16 | 8·4·5 = 17 | 5·4·6 = 15 | 10·5·6 = 21 |

### Ontology

| Record | v0.3.0 | perf round 1 | perf round 2 | perf round 3 | queries v0.3.0 | queries perf round 1 | queries perf round 2 | queries perf round 3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `nde-exact_autoimmune` | 3/3 | 3/3 | 3/3 | 3/3 | 7·3·8 = 18 | 4·4·4 = 12 | 3·5·4 = 12 | 3·3·1 = 7 |
| `nde-exact_cardiovascular` | 3/3 | 3/3 | 3/3 | 3/3 | 8·7·6 = 21 | 4·3·5 = 12 | 5·4·3 = 12 | 4·2·3 = 9 |
| `nde-expand_autoimmune` | 2/3 | 2/3 | 3/3 | 3/3 | 2·2·3 = 7 | 1·3·2 = 6 | 2·2·3 = 7 | 1·1·2 = 4 |
| `nde-expand_cardiovascular` | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·1 = 5 | 2·1·2 = 5 |
| `oard-kg-exact_metabolic` | 3/3 | 3/3 | 3/3 | 3/3 | 6·7·8 = 21 | 4·4·3 = 11 | 5·3·3 = 11 | 3·3·6 = 12 |
| `oard-kg-expand_metabolic` | 0/3 | 1/3 | 0/3 | 1/3 | 4·4·5 = 13 | 4·5·3 = 12 | 5·3·5 = 13 | 4·4·4 = 12 |
| `pankgraph-exact_hormonesecretion` | 3/3 | 3/3 | 3/3 | 3/3 | 3·4·5 = 12 | 3·3·3 = 9 | 3·3·3 = 9 | 3·4·3 = 10 |
| `pankgraph-expand_hormonesecretion` | 2/3 | 3/3 | 3/3 | 3/3 | 3·4·4 = 11 | 4·5·4 = 13 | 3·4·3 = 10 | 3·4·3 = 10 |
| `rdkg-exact_musculoskeletal` | 3/3 | 2/3 | 2/3 | 2/3 | 3·5·4 = 12 | 3·4·3 = 10 | 3·2·3 = 8 | 3·3·3 = 9 |
| `rdkg-exact_neurological` | 3/3 | 3/3 | 3/3 | 3/3 | 12·16·14 = 42 | 8·12·11 = 31 | 11·10·13 = 34 | 11·13·14 = 38 |
| `rdkg-expand_musculoskeletal` | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·3 = 7 | 2·3·1 = 6 | 2·3·1 = 6 | 5·1·3 = 9 |
| `rdkg-expand_neurological` | 2/3 | 3/3 | 2/3 | 3/3 | 17·11·7 = 35 | 11·9·8 = 28 | 15·13·7 = 35 | 10·8·8 = 26 |

## Rebuilding

```
uv run python results-opus-v030-perf/build_stats.py        # every table above, from the runs
uv run python results-opus-v030-perf/build_comparison.py   # the sixteen SVGs
./results-opus-v030-perf/build_png.sh                      # 2x PNG copies
uv run python results-opus-v030-perf/build_html.py         # SUMMARY.html
```
