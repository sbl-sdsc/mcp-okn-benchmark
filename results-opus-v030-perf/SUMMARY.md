# What changed between mcp-okn v0.3.0 and the perf branch

Opus 5.5 answering all three corpora — single-graph, cross-graph in three tool conditions, and
ontology — through **mcp-okn v0.3.0** and two rounds of the **`perf/benchmark-efficiency`** branch,
three attempts per record: **540 episodes** in three runs of 180.

[`results-opus-v010-v030/`](../results-opus-v010-v030/SUMMARY.md) found v0.3.0 answering as well as
v0.1.0 at 24% more cost per attempt, most of it in `get_schema` replies. The perf branch goes after
that cost and after the queries that fail. It was merged into mcp-okn as **0.4.0**
([sbl-sdsc/mcp-okn#48](https://github.com/sbl-sdsc/mcp-okn/pull/48)): round 2 plus the three changes
in §6. Its two rounds change nothing about what an agent can ask:
they shrink what comes back, stop queries that can only fail, and say why a query returned nothing.

**The headline: with the model held fixed, the second perf round answers more questions than v0.3.0
(174 exact attempts of 180 against 170), at 9% lower cost, with 55% less time spent inside the
server and 10% fewer queries.** Tool replies are a third smaller (49.1K → 32.7K characters per
attempt), and failed queries are down from 62 to 37. Eleven of the 37 never reached the endpoint:
mcp-okn returned a rewrite in under a second instead. The gain is largest where the full toolkit
meets a named graph: cross-graph with the KG named costs 15% less and spends 54% less time in the
server, and on the ontology corpus server time falls by 82%.

![overview.svg](overview.svg)

## 1. The three runs

| Run | Runs roots | mcp-okn | Model | Claude Code | When |
|---|---|---|---|---|---|
| **v0.3.0** | `runs-opus-{single,cross,ontology}_v030/` | 0.3.0 — `78b7317` | `claude-opus-5-5` | 2.1.302 | 2026-10-17 |
| **perf round 1** | `runs-opus-{single,cross,ontology}_perf/` | `449ec43` + `mcp-okn-perf.patch` | `claude-opus-5-5` | 2.1.319 | 2026-11-07 |
| **perf round 2** | `runs-opus-{single,cross,ontology}_perf2/` | `449ec43` + `mcp-okn-perf2.patch` | `claude-opus-5-5` | 2.1.319 | 2026-11-07/08 |

Every perf runs root carries the exact build it ran: `mcp-okn-base-commit*.txt` names the commit
and `mcp-okn-perf*.patch` is the uncommitted branch on top of it (`git apply` it to reproduce).
Everything else is the v0.3.0 setup unchanged: effort `high`, three attempts per record, the full
toolkit over stdio from a local checkout, and the same three cross-graph arms — the graph named, the
graph not named, and all but the query tools withheld at the proxy. All 60 prompts are
byte-identical across the three runs, and the answer keys are the same (graphs digest
`1d5b7c638b80` throughout).

The v0.3.0 run is the Opus 5.5 run of `results-opus-v010-v030/`, reused unchanged. The model there
came from the `opus` alias, which resolved to `claude-opus-5-5`; the perf runs pin
`claude-opus-5-5` explicitly.

**What round 1 changed** (`mcp-okn-perf.patch`, 23 files):

- **Compact replies.** Every tool reply is serialized without indentation, and `sparql_query`
  returns `{"columns", "data", "count"}` by default instead of repeating each variable name on every
  row. `get_schema` writes IRIs as `prefix:local` with the PREFIX lines given once, and drops
  constant columns.
- **Reply budgets.** A `sparql_query` reply over ~40K characters is cut to its leading rows with the
  full count. The bulk listings (`get_join_strategy` for one KG, `list_crosswalks`,
  `find_context_sources`, `get_valid_contrasts` without a tissue) return an index or summary
  instead of 60–670K characters.
- **Fail fast.** The SPARQL timeout dropped from 120 s, which equalled the harness's client
  timeout, to 60 s, and is passed to QLever so the endpoint stops the query too. Query shapes known
  to scan everything (an unanchored `?s ?p ?o` under a string FILTER, a label FILTER over a whole
  graph) get 15 s and a rewrite, unless the agent passes `allow_scan=True`.
- **`lookup_term(label)`**, a new tool: an exact-name index lookup in ubergraph that replaces
  label-FILTER scans for finding an ontology term's IRI.

**What round 2 added** (`mcp-okn-perf2.patch`, 26 files):

- **Zero-row diagnosis.** An empty reply now says where the rows were lost: which triple pattern
  or term matches nothing (with the forms the graph actually stores), which GRAPH blocks share no
  value, or that a FILTER removed them.
- **Refusing certain failures.** QLever evaluates a UNION branch, MINUS or EXISTS group on its own,
  so an all-variable triple inside one that is anchored only outside fails with "Tried to allocate
  235 GB". mcp-okn now refuses such a query before sending it and says how to rewrite it. A BIND or
  FILTER that names a variable its group cannot see gets a warning.
- **Standard prefixes.** An undeclared `rdf:`, `rdfs:`, `xsd:`, `owl:`, `skos:` and similar prefix
  is declared for the agent, and the reply says so. The logged query includes the declarations.
- **Gateway retries.** A 502/503/504 or a quick 429 is retried with backoff instead of being
  returned as an error.
- **Smaller schema replies.** Edge-property definitions are given once, and one reified-statement
  template replaces the per-relationship templates.

**The base commit is not v0.3.0.** `449ec43` is 32 commits after `78b7317` on `main`. Those
commits add crosswalks (bio101, medical-device-kg), rebuild medical-device-kg's schema, fill VoID
description text, and add deploy files. Among the thirteen graphs these corpora touch, only
`ubergraph_entities.csv` changed (6 lines). The new crosswalks do add rows to `get_join_strategy`
for several corpus graphs, which works against the perf numbers, not for them.

## 2. Accuracy

| Study / arm | v0.3.0 | perf round 1 | perf round 2 |
|---|---:|---:|---:|
| single | 36/36 | 36/36 | 36/36 |
| cross, KG named | 36/36 | 36/36 | 36/36 |
| cross, KG not named | 36/36 | 35/36 | 36/36 |
| cross, tools withheld | 32/36 | 35/36 | 35/36 |
| ontology | 30/36 | 32/36 | 31/36 |
| **all five** | **170/180** | **174/180** | **174/180** |
| mean F1 | 0.974 | 0.982 | 0.991 |
| always-exact records (of 60) | 53 | 55 | 56 |

**Nothing got worse.** On single-graph and cross-graph with the KG named, every attempt is exact in
every run. The not-named arm loses one attempt in round 1 (`ncipidkg` #2, the same record the
withheld arm misses) and recovers it in round 2.

**The withheld arm gains three attempts.** Its agents have only the query tools, so what they meet
is `sparql_query` itself: the 60 s limit, the 15 s scan stop, compact rows. v0.3.0's four misses
there (`biomarkerkg`, `ncipidkg` twice, `pankgraph`) come down to one `ncipidkg` attempt in each perf
round, and round 2's scores F1 0.70 against 0.20.

![outcome-cross.svg](outcome-cross.svg)

**The ontology corpus gains one or two attempts, and its misses are the agent's.** §5 reads each
one; none is a tool failure.

![outcome-ontology.svg](outcome-ontology.svg)

## 3. Cost and tokens

| Study / arm | v0.3.0 | perf round 1 | perf round 2 | round 2 vs v0.3.0 |
|---|---:|---:|---:|---:|
| single | $9.04 | $8.97 | $8.43 | −7% |
| cross, KG named | $13.06 | $12.39 | $11.05 | −15% |
| cross, KG not named | $17.21 | $16.00 | $15.30 | −11% |
| cross, tools withheld | $11.29 | $11.48 | $11.12 | −2% |
| ontology | $11.37 | $10.06 | $10.30 | −9% |
| **all five** | **$61.97** | **$58.89** | **$56.20** | **−9%** |

**Cost follows the cache, not the output.** With Claude Code's one-hour prompt cache, an attempt pays
2× for every token written to the cache — each tool reply, once — and 0.1× for every token read
back, which is the whole conversation again on every turn. Output is a small share.

| Per attempt, all five arms | v0.3.0 | perf round 1 | perf round 2 |
|---|---:|---:|---:|
| cache writes | 30.6K | 28.6K | 27.6K |
| cache reads | 157K | 151K | 138K |
| output tokens | 3.4K | 3.4K | 3.2K |
| turns | 9.9 | 10.0 | 9.7 |
| tool reply characters | 49.1K | 34.4K | 32.7K |

| Reply characters per attempt, by tool | v0.3.0 | perf round 1 | perf round 2 |
|---|---:|---:|---:|
| `get_schema` | 26.8K | 18.7K | 16.3K |
| `sparql_query` | 15.2K | 10.6K | 10.6K |
| `get_join_strategy` | 4.4K | 3.4K | 3.8K |
| `list_kgs` | 2.7K | 1.5K | 1.8K |

**Replies shrank by a third but cache writes by only a tenth.** The difference is everything
written to the cache that is not a tool reply: the system prompt, the agent's own text, and the tool
definitions. Claude Code defers MCP tool definitions behind a search and writes them into the
conversation when loaded, so every attempt re-writes them. An attribution of cache writes by turn in
round 1 put them at about 19%. They did not shrink: about 74K characters of descriptions and output
schemas in v0.3.0 and 77K in round 2 (one new tool, longer `sparql_query` notes).

The withheld arm barely moves on cost, as expected: it calls neither `get_schema` nor the listing
tools, which are where the reply savings are.

![cost-cross.svg](cost-cross.svg)

## 4. Queries and time

| Study / arm | v0.3.0 | perf round 1 | perf round 2 |
|---|---:|---:|---:|
| single | 2.7 | 2.9 | 2.7 |
| cross, KG named | 3.0 | 3.1 | 2.5 |
| cross, KG not named | 3.2 | 3.7 | 2.8 |
| cross, tools withheld | 9.3 | 9.4 | 9.2 |
| ontology | 5.7 | 4.3 | 4.5 |
| **queries, all five** | **860** | **846** | **778** |

*Queries per attempt.* Round 1 cut the ontology corpus's queries by a quarter: `lookup_term` (0.8
calls per attempt) replaced the label-FILTER searches for a root term's IRI. Round 2 cut the
cross-graph arms by about a fifth against round 1, in step with failed and empty queries halving:
fewer of them to retry.

**What every query came to** (count · seconds inside the server, all five arms):

| Outcome | v0.3.0 | perf round 1 | perf round 2 |
|---|---:|---:|---:|
| rows | 739 · 2979s | 737 · 1801s | 711 · 1762s |
| zero rows | 59 · 189s | 34 · 25s | 30 · 93s |
| refused before running | — | — | 11 · 0s |
| stopped at the 15 s scan limit | — | 3 · 46s | 3 · 61s |
| out of memory | 24 · 488s | 28 · 225s | 2 · 54s |
| timed out | 20 · 2400s | 15 · 922s | 11 · 709s |
| undeclared prefix | 16 · 4s | 16 · 4s | 9 · 2s |
| gateway / rate limit | 0 · 0s | 11 · 122s | 0 · 0s |
| other endpoint error | 2 · 2s | 2 · 0s | 1 · 0s |
| **all queries** | **860 · 6062s** | **846 · 3145s** | **778 · 2681s** |

- **Timeouts fall from 2,400 s to 709 s.** v0.3.0's timeouts each ran the full 120 s; the perf
  builds stop at 60 s and stop known scan shapes at 15 s. The four that remained 60 s timeouts in
  round 2 after an `allow_scan=True` retry are the agent overriding the stop. Across both rounds 86
  of 97 `allow_scan` queries succeeded, so the override stays.
- **Out-of-memory failures fall from 24 to 2**, because round 2 refuses 11 such queries in under a
  second. Of the two that still reached the endpoint, one (a UNION anchored by a sibling subquery)
  is refused since round 2 (§6); the other is a large VALUES join over spoke-genelab statements.
- **Zero-row queries halve** (59 → 30). In round 2, 27 of the 30 carried a `diagnosis`.
- **Undeclared prefixes:** round 2 declared standard prefixes on 325 queries. The 9 failures left
  were KG-specific prefixes (`biolink:`, `wobd:`), which round 2 did not yet cover (see §6).

| Server total · wall median, per arm | v0.3.0 | perf round 1 | perf round 2 |
|---|---:|---:|---:|
| single | 129s · 37s | 143s · 35s | 115s · 33s |
| cross, KG named | 546s · 42s | 403s · 37s | 249s · 36s |
| cross, KG not named | 448s · 45s | 348s · 44s | 273s · 43s |
| cross, tools withheld | 3462s · 130s | 1899s · 85s | 1812s · 102s |
| ontology | 1505s · 54s | 403s · 47s | 267s · 43s |
| **all five** | **6090s · 47s** | **3196s · 45s** | **2716s · 42s** |

**Wall time falls less than server time.** Per attempt, round 2 spends about 15 s in the server and
about 40 s in the model. Most of the remaining wall time is model turns, so from here fewer turns
matter more than faster queries.

![server-time-ontology.svg](server-time-ontology.svg)

## 5. The misses, one by one

Round 2's six misses:

- **`oard-kg-expand_metabolic`, all three attempts (F1 0.93).** It also misses three of three on
  v0.3.0 and two of three in round 1. The agent adds `?q a biolink:PhenotypicFeature` to the
  phenotype count, which drops one curated phenotype for one disease (Fabry: 93 against the key's
  94). The question does not ask for that filter, so this is agent judgment, not a tool failure.
- **`rdkg-exact_musculoskeletal` #3 (F1 0.00, also #3 in round 1).** The question says to use the
  disease term exactly, not its subtypes. Attempts 1 and 2 correctly submit an empty table; attempt
  3 expands through `subclass_of` and submits 33 rows.
- **`rdkg-expand_neurological` #2 (F1 0.80).** The same score and scorer's note as v0.3.0's #1.
- **`ncipidkg`, cross, tools withheld, #2 (F1 0.70).** The same record and attempt slot that
  v0.3.0 and round 1 miss, now with two of its three columns right instead of none.

Round 1 also missed `nde-expand_autoimmune` #2 (as v0.3.0 did) and `ncipidkg` #2 in the not-named
arm. Round 2 got both right. §8 lists every miss with the scorer's note.

## 6. Changes after round 2 (not measured here)

The round-2 failures led to three more changes, verified offline against the logged queries but
not part of any run above:

- **KG-specific prefixes.** When a query names GRAPHs whose `get_schema` replies all print a prefix
  with the same meaning, an undeclared use of it (`biolink:`, `wobd:`) is declared. All 9 of round
  2's prefix failures resolve, and run live they return rows (1–69). None of the 2,484 logged queries
  that ran successfully gets a different prefix.
- **Two more refusal shapes:** a UNION inside a subquery anchored by a sibling triple, and a UNION
  anchored by a sibling subquery. Replayed over all 8,865 unique logged queries, these block 5 more,
  all of which had failed with out-of-memory errors. No query that previously ran is blocked.
- **Zero-row diagnosis inside UNIONs** (each branch tested; a VALUES list of absent IRIs named) and
  dedented tool descriptions (77.2K → 73.5K characters).

Together they address about 15 failed queries in 180 episodes.

## 7. Caveats

- **Two runs, three weeks apart, on a shared endpoint.** v0.3.0 ran on 2026-10-17, the perf runs on
  2026-11-07/08. The federation endpoint's load and caching differ by day, so server seconds are
  indicative. The count of failed queries by kind is the steadier measure. Part of the timeout
  saving is the lower timeout itself, which is by design.
- **Claude Code moved from 2.1.302 to 2.1.319** between v0.3.0 and the perf runs. The two perf
  rounds share a CLI.
- **The withheld arm is not tool-for-tool identical.** v0.3.0 withholds 20 of its 23 tools and
  leaves `sparql_query`, `expand_ontology_term` and `get_valid_contrasts`. The perf builds have 24
  tools and withhold 22, leaving the first two. Omitting `get_valid_contrasts` was a gap in v0.3.0's
  withhold list, closed here.
- **Reply sizes come from `calls.json`, which caps a logged reply at 32,000 characters.** Every run
  hit the cap at least once, so v0.3.0's largest replies are understated, and the true reply saving
  is somewhat larger than shown.
- **The harness's own `queries_errored` metric undercounts the perf builds.** They return a failed
  query as an ordinary reply with an `error` key, not an MCP error. Every failure count here is
  classified from the calls themselves, the same way for all three runs.
- **n is small.** Twelve records, three attempts. A difference of one or two attempts in an arm is
  one or two episodes.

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

## 9. Per record

Exact attempts, then queries per attempt (attempt 1 · 2 · 3 = total).

### Single graph

| Record | v0.3.0 | perf round 1 | perf round 2 | queries v0.3.0 | queries perf round 1 | queries perf round 2 |
|---|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 2·3·5 = 10 | 3·3·2 = 8 | 3·3·4 = 10 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·2·3 = 7 | 2·2·2 = 6 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3·2·2 = 7 | 2·2·2 = 6 | 2·3·3 = 8 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3·3·2 = 8 | 3·3·3 = 9 | 3·3·3 = 9 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 4·2·4 = 10 | 4·3·3 = 10 | 3·2·3 = 8 |
| `nde` | 3/3 | 3/3 | 3/3 | 1·1·2 = 4 | 2·2·2 = 6 | 2·2·1 = 5 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 3·2·3 = 8 | 3·2·2 = 7 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 4·4·3 = 11 | 4·2·3 = 9 | 2·2·3 = 7 |
| `prokn` | 3/3 | 3/3 | 3/3 | 4·2·3 = 9 | 5·4·2 = 11 | 4·3·2 = 9 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3·3·3 = 9 | 4·5·4 = 13 | 5·3·3 = 11 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 4·3·3 = 10 | 4·4·4 = 12 | 4·3·3 = 10 |

### Cross graph, KG named

| Record | v0.3.0 | perf round 1 | perf round 2 | queries v0.3.0 | queries perf round 1 | queries perf round 2 |
|---|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3·4·2 = 9 | 2·2·2 = 6 | 2·2·2 = 6 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 6·3·4 = 13 | 4·3·8 = 15 | 3·3·4 = 10 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 6·3·2 = 11 | 2·11·10 = 23 | 4·2·3 = 9 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 7·4·9 = 20 | 4·4·3 = 11 | 6·5·4 = 15 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 2·2·5 = 9 | 3·2·9 = 14 | 3·2·3 = 8 |
| `nde` | 3/3 | 3/3 | 3/3 | 3·3·2 = 8 | 2·2·1 = 5 | 2·2·2 = 6 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 1·2·1 = 4 | 1·1·1 = 3 | 1·1·1 = 3 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 4·3·3 = 10 | 4·4·3 = 11 | 5·5·2 = 12 |
| `prokn` | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·2·1 = 4 | 1·1·1 = 3 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3·5·4 = 12 | 2·3·3 = 8 | 3·2·2 = 7 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3·2·2 = 7 | 3·2·3 = 8 | 2·3·2 = 7 |

### Cross graph, KG not named

| Record | v0.3.0 | perf round 1 | perf round 2 | queries v0.3.0 | queries perf round 1 | queries perf round 2 |
|---|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 15·2·2 = 19 | 2·2·2 = 6 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 3·4·4 = 11 | 5·6·4 = 15 | 4·4·9 = 17 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 5·10·2 = 17 | 9·10·4 = 23 | 4·4·4 = 12 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 7·7·7 = 21 | 5·6·6 = 17 | 3·4·3 = 10 |
| `ncipidkg` | 3/3 | 2/3 | 3/3 | 4·4·4 = 12 | 4·3·5 = 12 | 3·3·3 = 9 |
| `nde` | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·1·2 = 5 | 2·2·1 = 5 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 1·3·1 = 5 | 2·1·1 = 4 | 2·1·1 = 4 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 6·2·3 = 11 | 3·5·3 = 11 |
| `prokn` | 3/3 | 3/3 | 3/3 | 2·1·1 = 4 | 1·1·1 = 3 | 1·1·1 = 3 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3·8·4 = 15 | 4·4·6 = 14 | 4·5·5 = 14 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 3·2·3 = 8 | 2·2·2 = 6 |

### Cross graph, tools withheld

| Record | v0.3.0 | perf round 1 | perf round 2 | queries v0.3.0 | queries perf round 1 | queries perf round 2 |
|---|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 11·5·8 = 24 | 8·9·11 = 28 | 8·11·8 = 27 |
| `biomarkerkg` | 2/3 | 3/3 | 3/3 | 15·12·16 = 43 | 14·17·17 = 48 | 12·15·15 = 42 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 15·13·9 = 37 | 15·7·14 = 36 | 12·14·13 = 39 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 9·7·9 = 25 | 9·9·10 = 28 | 9·9·8 = 26 |
| `ncipidkg` | 1/3 | 2/3 | 2/3 | 10·15·9 = 34 | 12·12·11 = 35 | 10·17·10 = 37 |
| `nde` | 3/3 | 3/3 | 3/3 | 4·4·5 = 13 | 6·8·8 = 22 | 6·6·8 = 20 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 8·9·7 = 24 | 9·10·11 = 30 | 6·11·9 = 26 |
| `pankgraph` | 2/3 | 3/3 | 3/3 | 10·15·18 = 43 | 11·10·11 = 32 | 10·16·11 = 37 |
| `prokn` | 3/3 | 3/3 | 3/3 | 8·9·10 = 27 | 7·6·5 = 18 | 6·8·6 = 20 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 10·7·9 = 26 | 7·8·9 = 24 | 7·7·6 = 20 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 6·11·6 = 23 | 10·5·7 = 22 | 8·7·7 = 22 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 5·5·6 = 16 | 8·4·5 = 17 | 5·4·6 = 15 |

### Ontology

| Record | v0.3.0 | perf round 1 | perf round 2 | queries v0.3.0 | queries perf round 1 | queries perf round 2 |
|---|---:|---:|---:|---:|---:|---:|
| `nde-exact_autoimmune` | 3/3 | 3/3 | 3/3 | 7·3·8 = 18 | 4·4·4 = 12 | 3·5·4 = 12 |
| `nde-exact_cardiovascular` | 3/3 | 3/3 | 3/3 | 8·7·6 = 21 | 4·3·5 = 12 | 5·4·3 = 12 |
| `nde-expand_autoimmune` | 2/3 | 2/3 | 3/3 | 2·2·3 = 7 | 1·3·2 = 6 | 2·2·3 = 7 |
| `nde-expand_cardiovascular` | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·1 = 5 |
| `oard-kg-exact_metabolic` | 3/3 | 3/3 | 3/3 | 6·7·8 = 21 | 4·4·3 = 11 | 5·3·3 = 11 |
| `oard-kg-expand_metabolic` | 0/3 | 1/3 | 0/3 | 4·4·5 = 13 | 4·5·3 = 12 | 5·3·5 = 13 |
| `pankgraph-exact_hormonesecretion` | 3/3 | 3/3 | 3/3 | 3·4·5 = 12 | 3·3·3 = 9 | 3·3·3 = 9 |
| `pankgraph-expand_hormonesecretion` | 2/3 | 3/3 | 3/3 | 3·4·4 = 11 | 4·5·4 = 13 | 3·4·3 = 10 |
| `rdkg-exact_musculoskeletal` | 3/3 | 2/3 | 2/3 | 3·5·4 = 12 | 3·4·3 = 10 | 3·2·3 = 8 |
| `rdkg-exact_neurological` | 3/3 | 3/3 | 3/3 | 12·16·14 = 42 | 8·12·11 = 31 | 11·10·13 = 34 |
| `rdkg-expand_musculoskeletal` | 3/3 | 3/3 | 3/3 | 2·2·3 = 7 | 2·3·1 = 6 | 2·3·1 = 6 |
| `rdkg-expand_neurological` | 2/3 | 3/3 | 2/3 | 17·11·7 = 35 | 11·9·8 = 28 | 15·13·7 = 35 |

## Rebuilding

```
uv run python results-opus-v030-perf/build_stats.py        # every table above, from the runs
uv run python results-opus-v030-perf/build_comparison.py   # the sixteen SVGs
./results-opus-v030-perf/build_png.sh                      # 2x PNG copies
uv run python results-opus-v030-perf/build_html.py         # SUMMARY.html
```
