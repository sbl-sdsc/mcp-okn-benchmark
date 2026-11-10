# What changed between mcp-okn v0.3.0 and v0.6.3

Opus 5.5 answers all three corpora: single-graph, cross-graph in three tool conditions, and ontology. It runs against six mcp-okn releases, with three attempts per record: **1,080 episodes** in six runs of 180.

| Release | What it changed |
|---|---|
| **v0.3.0** | the baseline |
| **v0.4.0** ([sbl-sdsc/mcp-okn#48](https://github.com/sbl-sdsc/mcp-okn/pull/48)) | compact replies, reply budgets, fail-fast timeouts, `lookup_term`, zero-row diagnosis, refusing certain-to-fail queries, standard and KG prefixes, gateway retries |
| **v0.5.0** ([#50](https://github.com/sbl-sdsc/mcp-okn/pull/50)) | shorter tool descriptions, schemas fetched in one turn, leaner replies, ASK results |
| **v0.6.0** ([#54](https://github.com/sbl-sdsc/mcp-okn/pull/54)) | core tools loaded upfront in Claude Code, `query_template` in the reply's prefixes; also carries 0.5.1's graph-scoped resolution of a clashing `kg:` prefix ([#52](https://github.com/sbl-sdsc/mcp-okn/pull/52)) |
| **v0.6.2** ([#58](https://github.com/sbl-sdsc/mcp-okn/pull/58)) | 52 faster crosswalk join skeletons, an opt-in `# okn:prefilter` namespace prefilter carried by 58 of them, a rewrite hint for slow literal prefix tests; also carries 0.6.1's `lookup_term` loaded upfront, exact matches before looser synonyms, and a warning for a `FILTER EXISTS` that cannot see its variable ([#55](https://github.com/sbl-sdsc/mcp-okn/pull/55)–[#57](https://github.com/sbl-sdsc/mcp-okn/pull/57)) |
| **v0.6.3** ([#60](https://github.com/sbl-sdsc/mcp-okn/pull/60)) | a `VALUES` list feeding an open predicate rewritten as a UNION of constants, `lookup_term`'s `VALUES` moved into each UNION branch, an rdkg usage note on its transitive `subclass_of`, and an rdkg-to-Expression-Atlas gene crosswalk (C34) |

[`results-opus-v010-v030/`](../results-opus-v010-v030/SUMMARY.md) found v0.3.0 answering as well as v0.1.0 at 24% more cost per attempt, most of it in `get_schema` replies. The three releases after it go after that cost and after the queries that fail. v0.6.2 makes the catalog's join skeletons faster and, through 0.6.1, loads `lookup_term` upfront. v0.6.3 rewrites one slow query shape and adds an rdkg note and crosswalk. None of them changes what an agent can ask. They shrink what comes back, stop queries that can only fail, and say why a query returned nothing.

**The headline: with the model held fixed, v0.6.0 costs 25% less than v0.3.0 and 8% less than v0.5.0.** It answers 171 of 180 against v0.5.0's 175. Each of the four extra misses is an agent choice made after a correct query (§5). v0.4.0 was 10% cheaper than v0.3.0, and v0.5.0 18%.

**v0.6.2 holds that cost ($46.49, −0.6%) and answers 174 of 180.** Both full-toolkit cross-graph arms are exact on every attempt, and their time inside the server falls by 38–50%. The ontology corpus spends more time in the server, nearly all of it in four agent-written probes (§4). Its six misses are again agent choices (§5).

**v0.6.3 answers 179 of 180, the most of any run, at $44.16 (−5% against v0.6.2, −29% against v0.3.0).** The ontology corpus is exact on all 36 attempts for the first time. Failed queries fall from 33 to 12, and time inside the server from 2,572 s to 2,007 s. The one miss has the right rows plus two extra columns (§5).

| All 180 episodes | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 | v0.6.3 vs v0.3.0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact attempts | 173 | 175 | 175 | 171 | 174 | 179 | +6 |
| Cost | $61.97 | $55.96 | $50.58 | $46.78 | $46.49 | $44.16 | −29% |
| Cache writes per attempt | 30.6K | 27.5K | 24.7K | 21.5K | 21.2K | 20.3K | −34% |
| Time inside the server | 6,090 s | 3,033 s | 2,544 s | 2,614 s | 2,572 s | 2,007 s | −67% |
| Queries | 860 | 796 | 758 | 791 | 808 | 706 | −18% |
| Failed queries | 62 | 38 | 31 | 34 | 33 | 12 | −50 |
| Tool reply characters per attempt | 49.1K | 33.0K | 30.1K | 30.6K | 30.2K | 30.0K | −39% |

Ten of v0.6.0's 34 failed queries never reached the endpoint (12 of 38 in v0.4.0, 10 of 31 in v0.5.0, 13 of 33 in v0.6.2, 4 of 12 in v0.6.3): mcp-okn returned a rewrite in under a second instead. Against v0.3.0, the cost gain is largest where the full toolkit is in play: −28% single-graph, −25% and −28% cross-graph with the KG named and not named, −30% ontology. In v0.6.3 those are −30%, −27%, −30% and −36%.

![overview.svg](overview.svg)

## 1. The six runs

| Run | Runs roots | mcp-okn | Model | Claude Code | When |
|---|---|---|---|---|---|
| **v0.3.0** | `runs-opus-{single,cross,ontology}_v030/` | 0.3.0 — `78b7317` | `claude-opus-5-5` | 2.1.302 | 2026-10-17 |
| **v0.4.0** | `runs-opus-{single,cross,ontology}_v040/` | 0.4.0 — `888d7d6` | `claude-opus-5-5` | 2.1.319 | 2026-11-08 |
| **v0.5.0** | `runs-opus-{single,cross,ontology}_v050/` | 0.5.0 — `d6e1d2c` | `claude-opus-5-5` | 2.1.319 | 2026-11-08 |
| **v0.6.0** | `runs-opus-{single,cross,ontology}_v060/` | 0.6.0 — `5e201f8` | `claude-opus-5-5` | 2.1.319 | 2026-11-08 |
| **v0.6.2** | `runs-opus-{single,cross,ontology}_v062/` | 0.6.2 — `0707cab` | `claude-opus-5-5` | 2.1.319 | 2026-11-09 |
| **v0.6.3** | `runs-opus-{single,cross,ontology}_v063/` | 0.6.3 — `8fa1d9f` | `claude-opus-5-5` | 2.1.321 / 2.1.322 | 2026-11-09 |

Each root from v0.4.0 on names its release in `mcp-okn-commit.txt`:
- The v0.4.0, v0.6.2 and v0.6.3 runs are `git archive` of the release tag, unmodified.
- The v0.5.0 and v0.6.0 runs were recorded during development, each as an uncommitted patch on the release before it (0.4.0 and 0.5.1). Applied to its base, each patch gives the release's code exactly; the releases add only the version string, and for 0.5.0 three README rows. `command.txt` and the logs in those roots keep the paths they ran under.

Everything else is the v0.3.0 setup unchanged:
- effort `high`;
- three attempts per record;
- the full toolkit over stdio from a local checkout;
- the same three cross-graph arms: the graph named, the graph not named, and all but the query tools withheld at the proxy.

All 60 prompts are byte-identical across the six runs. The answer keys are the same throughout (graphs digest `1d5b7c638b80`), except `oard-kg-expand_metabolic`'s, which was corrected after the v0.5.0 and v0.6.0 runs. Every run is scored against the corrected key (§6). Before the v0.6.2 and v0.6.3 runs, every key was re-run live and matched its cached rows on all 36 records.

**The harness changed once, between v0.6.2 and v0.6.3** ([mcp-okn-benchmark#10](https://github.com/sbl-sdsc/mcp-okn-benchmark/pull/10)):
- `submit_csv`'s description said "Call this exactly once", though the proxy already kept the last call. It now says only the last call counts. In v0.6.3, 2 of 180 attempts called it more than once, against none before; both ended exact.
- The scorer reports a further tier, exact on the requested columns, which ignores extra columns. The exact counts here do not use it.
- Comments in the ontology `.rq` files were corrected. That changed the stored key fingerprints but not the keys' query text or rows.

The v0.3.0 run is the Opus 5.5 run of `results-opus-v010-v030/`, reused unchanged. Its model came from the `opus` alias, which resolved to `claude-opus-5-5`. The later runs pin `claude-opus-5-5` explicitly.

**What v0.4.0 changed:**

- **Compact replies.** Every tool reply is serialized without indentation. `sparql_query` returns `{"columns", "data", "count"}` by default instead of repeating each variable name on every row. `get_schema` writes IRIs as `prefix:local`, gives the PREFIX lines once, drops constant columns, gives edge-property definitions once, and uses one reified-statement template instead of one per relationship.
- **Reply budgets.**
  - A `sparql_query` reply over ~40K characters is cut to its leading rows, with the full count.
  - The bulk listings return an index or summary instead of 60–670K characters: `get_join_strategy` for one KG, `list_crosswalks`, and `find_context_sources` and `get_valid_contrasts` without a tissue.
- **Fail fast.**
  - The SPARQL timeout dropped from 120 s to 60 s. The old value equalled the harness's client timeout. The new one is passed to QLever, so the endpoint stops the query too.
  - Query shapes known to scan everything get 15 s and a rewrite, unless the agent passes `allow_scan=True`. These are an unanchored `?s ?p ?o` under a string FILTER, and a label FILTER over a whole graph.
- **`lookup_term(label)`**, a new tool. It is an exact-name index lookup in ubergraph, and replaces label-FILTER scans for finding an ontology term's IRI.
- **Zero-row diagnosis.** An empty reply says where the rows were lost. It names the triple pattern or term that matches nothing (with the forms the graph actually stores), the GRAPH blocks that share no value, the FILTER that removed the rows, or, inside a UNION, the branch that is empty and a VALUES list of absent IRIs.
- **Refusing certain failures.** QLever evaluates a UNION branch, MINUS or EXISTS group on its own. An all-variable triple inside one, anchored only outside it, therefore fails with "Tried to allocate 235 GB". mcp-okn refuses such a query before sending it, including a UNION inside a subquery anchored by a sibling triple and a UNION anchored by a sibling subquery, and says how to rewrite it. A BIND or FILTER that names a variable its group cannot see gets a warning.
- **Prefixes.** An undeclared `rdf:`, `rdfs:`, `xsd:`, `owl:`, `skos:` or similar prefix is declared for the agent, and so is a KG prefix (`biolink:`, `wobd:`) when every GRAPH the query names prints it with the same meaning. The reply says so, and the logged query includes the declarations.
- **Gateway retries.** A 502, 503 or 504, or a quick 429, is retried with backoff instead of being returned as an error.

**What v0.5.0 changed:**

- **Shorter tool descriptions.** These four definitions are re-written to the prompt cache in every episode:

  | Tool | v0.4.0 (chars) | v0.5.0 (chars) |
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

**What v0.6.0 changed** (with 0.5.1's prefix fix):

- **Core tools load upfront.** `sparql_query`, `get_schema` and `get_join_strategy` carry `_meta {"anthropic/alwaysLoad": true}`. Claude Code (2.1.285+) then loads them with the system prompt instead of deferring them behind ToolSearch. The agent needs no loading turn, and the three definitions sit in the cached prefix instead of being written mid-conversation in every episode. The other 21 tools still load on demand, as does the harness's `submit_csv`.
- **`query_template` in the reply's prefixes.** `get_schema(match=...)` gives each reified relationship a template. The templates used to declare their own PREFIX lines, spell other IRIs in full, and call the graph's namespace `schema:` where the rest of the reply says `kg:`. They now use the reply's `sparql_prefixes` and standard names. Live, all 107 templates return the same rows in 29% fewer characters (84,037 → 59,488).
- **Graph-scoped KG prefixes** (0.5.1). When two graphs in one query both print a prefix such as `kg:`, each meaning its own namespace, it is resolved by the GRAPH block that uses it instead of being left undeclared.

**What v0.6.2 changed** (with 0.6.1):

- **52 faster join skeletons.** The `skeleton_query` that `get_join_strategy` returns for 52 of the 269 crosswalks was restructured. They split a `label|hasExactSynonym` path into UNION branches, filter inside each UNION branch, drive from the smaller typed side, and test literal prefixes without `STR()`. On the endpoint with QLever's cache bypassed, the 52 take 78 s together instead of 734 s, each returning its verified count.
- **An opt-in namespace prefilter.** A query with a `# okn:prefilter` comment line gets an exact IRI range in front of each `STRSTARTS(STR(?x), "http…")` test, which lets QLever skip index blocks. 58 skeletons carry the line. It is opt-in because, on agent-written queries, it saved about 1% overall and made a few up to 10× slower.
- **A rewrite hint** for a timed-out literal prefix test: drop the `STR()`.
- **`lookup_term` loads upfront** (0.6.1). It joins the three core tools under `anthropic/alwaysLoad`, adding about 1.9K characters to every session's cached prefix. In v0.6.0 it was the one lookup tool still behind ToolSearch, and ontology agents mostly stopped calling it.
- **`lookup_term` returns looser synonym matches only when nothing matches exactly** (0.6.1), so `lookup_term("cardiovascular disease")` no longer returns HP's "Abnormality of the cardiovascular system" beside the disease terms.
- **A warning for a `FILTER EXISTS` that cannot see its variable** (0.6.1), where EXISTS would keep every row and NOT EXISTS drop every row.

**What v0.6.3 changed:**

- **`VALUES` feeding an open predicate is written inline.** A query such as `VALUES ?cond { <a> <b> } … { ?a ?p ?cond . ?a a ?cls }` made QLever plan a scan of the whole graph. `run_sparql` now sends it as a UNION with each IRI written in place, where that provably returns the same rows. The guards and the replay over logged benchmark queries are in [#60](https://github.com/sbl-sdsc/mcp-okn/pull/60): 98 rewritten queries went from 541 s to 57 s, and none got slower.
- **`lookup_term` puts its `VALUES` inside each of its five UNION branches.** The old placement hit out-of-memory under endpoint load.
- **An rdkg usage note** in `get_schema("rdkg")`. It says that `biolink:subclass_of` is stored transitively, so one hop already reaches every descendant (1,832 diseases under MONDO_0002081), and that `has_phenotype`'s reverse edges only mirror the forward ones.
- **Crosswalk C34-entrez-rdkg-gxa**, joining rdkg's `identifiers.org/ncbigene/` genes to the Expression Atlas's `ncbi.nlm.nih.gov/gene/` (9,219 of 9,293 genes).

**v0.4.0 is not only the performance work.** It also carries the 32 commits made on `main` after v0.3.0 and before that work began. Those add crosswalks (bio101, medical-device-kg), rebuild medical-device-kg's schema, fill VoID description text, and add deploy files. Among the thirteen graphs these corpora touch, only `ubergraph_entities.csv` changed (6 lines). The new crosswalks do add rows to `get_join_strategy` for several corpus graphs, which works against the cost numbers, not for them.

## 2. Accuracy

| Study / arm | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|
| single | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 | 36/36 |
| cross, KG named | 36/36 | 36/36 | 36/36 | 35/36 | 36/36 | 36/36 |
| cross, KG not named | 36/36 | 36/36 | 36/36 | 34/36 | 36/36 | 36/36 |
| cross, tools withheld | 32/36 | 34/36 | 33/36 | 35/36 | 35/36 | 35/36 |
| ontology | 33/36 | 33/36 | 34/36 | 31/36 | 31/36 | 36/36 |
| **all five** | **173/180** | **175/180** | **175/180** | **171/180** | **174/180** | **179/180** |
| mean F1 | 0.975 | 0.978 | 0.984 | 0.981 | 0.972 | 0.994 |
| always-exact records (of 60) | 54 | 56 | 56 | 53 | 56 | 59 |

On single-graph, every attempt is exact in every run, and in both full-toolkit cross-graph arms every attempt through v0.5.0. v0.6.0 drops three attempts across those two arms. Two `ncipidkg` answers carry an extra row tied at the cutoff, and one `biomarkerkg` answer widens what counts as a pathway (§5). v0.6.2 is exact on all 72 again, and so is v0.6.3. v0.6.2's mean F1 is lower even so, because three of its five misses score 0: a zero is an answer with an extra column or a widened count, not an empty one.

**The withheld arm gains two attempts in v0.4.0, gives one back in v0.5.0, and is at 35 of 36 in v0.6.0.** Its agents have only the query tools, so what they meet is `sparql_query` itself: the 60 s limit, the 15 s scan stop, compact rows. v0.3.0's four misses there (`biomarkerkg`, `ncipidkg` twice, `pankgraph`) come down to one `ncipidkg` attempt in each of v0.4.0 and v0.5.0, scoring F1 0.70 against 0.20, and none in v0.6.0.

The other withheld misses are `prokn`, once in v0.4.0 and twice in v0.5.0. Each is the agent's choice of join:
- v0.4.0 #3 and v0.5.0 #1 kept only the compounds typed `schema:Drug`, which loses Toluene, Naphthalene and other industrial chemicals.
- v0.5.0 #3 put SMILES in the structure-identifier column instead of the InChIKey.

The `schema:Drug` filter appears under both v0.4.0's and v0.5.0's `sparql_query` descriptions, so the shorter description is not what causes it. Neither description says anything about either choice. All three v0.6.0 attempts joined on the InChIKey without a class filter. v0.6.0's one withheld miss, `biomarkerkg` #3, stops at nine rows, before a three-way tie that the key breaks by symbol. v0.6.2's one withheld miss is the same record and attempt number, for a different reason: it counts `dcterms:isPartOf` as pathway membership. v0.6.3's one withheld miss is `spoke-okn` #1, with the right rows and two extra IRI columns.

![outcome-cross.svg](outcome-cross.svg)

**The ontology corpus holds at 33 in v0.4.0, gains one in v0.5.0, loses three in v0.6.0 and stays at 31 in v0.6.2; the misses are the agent's.** §5 reads each one; none is a tool failure. `rdkg-exact_musculoskeletal` accounts for two misses in v0.4.0, one in v0.5.0, two in v0.6.0 and two in v0.6.2. These counts use the corrected `oard-kg-expand_metabolic` key (§6).

**v0.6.3 is exact on all 36 ontology attempts.** The two records that cost v0.6.2 four misses are the two the release addresses:
- **`rdkg-exact_musculoskeletal`, 3 of 3.** All 12 rdkg ontology attempts received the new usage note, and all three attempts here submit the empty table. Each one quotes the note's figure ("rdkg lists 1,832 diseases under it") while declining to expand.
- **`rdkg-expand_neurological`, 3 of 3, in 13 queries against 27.** All three attempts received the C34 crosswalk from `get_join_strategy` and ran 10–11 turns, against 13–21 in v0.6.2. None added the gene-IRI column that cost v0.4.0 and v0.6.2 their misses here.
- `nde-expand_cardiovascular`, the record whose tie at 33 datasets cost v0.6.0 two misses and v0.6.2 one, is exact on all three attempts. Attempt 2 is one of the two attempts that called `submit_csv` twice (§1).

Claude Code updated itself to 2.1.322 during the withheld arm, so the whole ontology arm ran on that version (§6).

![outcome-ontology.svg](outcome-ontology.svg)

## 3. Cost and tokens

| Study / arm | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 | v0.6.3 vs v0.3.0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| single | $9.04 | $8.38 | $7.98 | $6.49 | $6.25 | $6.29 | −30% |
| cross, KG named | $13.06 | $11.47 | $10.22 | $9.84 | $9.75 | $9.57 | −27% |
| cross, KG not named | $17.21 | $14.26 | $13.08 | $12.47 | $12.34 | $12.00 | −30% |
| cross, tools withheld | $11.29 | $11.68 | $10.40 | $10.00 | $10.00 | $9.04 | −20% |
| ontology | $11.37 | $10.18 | $8.91 | $7.99 | $8.15 | $7.26 | −36% |
| **all five** | **$61.97** | **$55.96** | **$50.58** | **$46.78** | **$46.49** | **$44.16** | **−29%** |

**Cost follows the cache, not the output.** Claude Code uses a one-hour prompt cache:
- Every token written to the cache costs 2×. Each tool reply is written once.
- Every token read back costs 0.1×. The whole conversation is read again on every turn.
- Output is a small share.

| Per attempt, all five arms | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|
| cache writes | 30.6K | 27.5K | 24.7K | 21.5K | 21.2K | 20.3K |
| cache reads | 157K | 136K | 117K | 132K | 138K | 126K |
| output tokens | 3.4K | 3.2K | 3.0K | 3.1K | 3.1K | 2.9K |
| turns | 9.9 | 9.8 | 9.6 | 9.7 | 9.9 | 9.3 |
| tool reply characters | 49.1K | 33.0K | 30.1K | 30.6K | 30.2K | 30.0K |

| Reply characters per attempt, by tool | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|
| `get_schema` | 26.8K | 16.6K | 15.9K | 15.5K | 15.6K | 15.8K |
| `sparql_query` | 15.2K | 11.0K | 9.3K | 9.9K | 9.5K | 8.8K |
| `get_join_strategy` | 4.4K | 3.8K | 2.8K | 4.1K | 4.2K | 4.0K |
| `list_kgs` | 2.7K | 1.4K | 1.9K | 1.1K | 0.8K | 1.3K |

**v0.4.0 shrank replies by a third but cache writes by only a tenth.** The difference is everything written to the cache that is not a tool reply: the system prompt, the agent's own text, and the tool definitions. Claude Code defers MCP tool definitions behind a search. It writes them into the conversation when they are loaded, so every attempt writes them again. An attribution of cache writes by turn, on a development build of 0.4.0, put the tool definitions at about 19%. v0.4.0 did not shrink them: about 74K characters of descriptions and output schemas in both v0.3.0 and v0.4.0, which has one more tool.

**v0.5.0 went after that remainder.** Cache writes fell by 2.8K tokens per attempt, and cache reads by 19K (−14% against v0.4.0), with turns flat. Each turn re-reads a smaller conversation.

**v0.6.0 took the core definitions out of the conversation.**
- With `sparql_query`, `get_schema` and `get_join_strategy` loaded upfront, ToolSearch turns account for about 1.4K tokens of cache writes per attempt, down from 4.1K in v0.5.0. Cache writes fall another 3.2K per attempt (−13%).
- Cache reads rise by 15K (117K → 132K). The three definitions, about 7K characters, are now in every turn's prefix, and turns did not fall (9.6 → 9.7). A read costs a twentieth of a write, so the trade pays: cost falls 8%.
- The harness's `submit_csv` stays deferred, so most attempts still make one ToolSearch call, at the end: 227 calls in 180 attempts, 164 of them for `submit_csv` alone.
- The template rewrite barely shows in the totals. `get_schema` replies fall from 15.9K to 15.5K characters per attempt, because few attempts ask for `match=`.

**v0.6.2 leaves the token profile where v0.6.0 put it.** Its rewritten skeletons are about 94 characters longer, and `get_join_strategy` replies grow from 4.1K to 4.2K characters per attempt. Cache writes fall by 0.3K per attempt. Cache reads rise by 6K, as expected with `lookup_term`'s definition now in every turn's prefix and 0.2 more turns, and cost falls 0.6%. ToolSearch calls fall from 227 to 215, 175 of them for `submit_csv` alone.

**v0.6.3 saves through fewer turns, not smaller replies.** Reply characters are flat (30.2K → 30.0K per attempt), as the release intended: it changes what a query costs the endpoint, not what comes back. Turns fall from 9.9 to 9.3 per attempt, and cache reads from 138K to 126K, because each turn re-reads the conversation. Most of the fall is in the ontology corpus (11.8 → 10.2 turns, $8.15 → $7.26) and the withheld arm (12.4 → 11.7 turns, $10.00 → $9.04).

**Schemas come in one turn more often once nothing has to be loaded first.** These are cross-graph attempts that called `get_schema` twice, counted by whether both calls came in one turn:

| Arm | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 |
|---|---|---|---|---|---|---|
| KG named | 21 of 32 | 18 of 35 | 24 of 34 | **32 of 35** | **32 of 34** | **33 of 36** |
| KG not named | 13 of 35 | 10 of 34 | 13 of 36 | **20 of 36** | **20 of 35** | **21 of 36** |

v0.5.0's same-turn instruction helped only where the KGs are named. With the graphs not named, the agent often learns the second graph only from the first schema or from `list_kgs`. v0.6.0 lifts both arms. Its agents no longer spend the first turn loading tools, and most call both schemas in that turn.

The withheld arm moves least on cost, as expected: it calls neither `get_schema` nor the listing tools, which are where the reply savings are. In v0.4.0 it costs 3% more than in v0.3.0, with more queries (9.3 → 10.1 per attempt) and more turns (12.3 → 13.1).

![cost-cross.svg](cost-cross.svg)

## 4. Queries and time

| Study / arm | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|
| single | 2.7 | 2.7 | 2.7 | 2.6 | 2.5 | 2.3 |
| cross, KG named | 3.0 | 2.7 | 2.4 | 3.1 | 3.1 | 2.8 |
| cross, KG not named | 3.2 | 2.7 | 2.7 | 3.1 | 2.8 | 2.4 |
| cross, tools withheld | 9.3 | 10.1 | 9.1 | 8.4 | 9.3 | 8.6 |
| ontology | 5.7 | 3.9 | 4.2 | 4.8 | 4.8 | 3.5 |
| **queries, all five** | **860** | **796** | **758** | **791** | **808** | **706** |

*Queries per attempt.*
- v0.4.0 cut the ontology corpus's queries by a third. `lookup_term` (0.89 calls per attempt) replaced the label-FILTER searches for a root term's IRI. The full-toolkit cross-graph arms fell by a tenth to a sixth, in step with failed and empty queries falling: there were fewer of them to retry.
- v0.5.0 changes little here, as it was meant to.
- v0.6.0 runs more queries in the full-toolkit cross-graph arms (2.4 → 3.1 with the KG named) and the ontology corpus (4.2 → 4.8). Neither of its changes touches what a query returns. In the ontology corpus, `lookup_term` use falls from 0.83 to 0.22 calls per attempt: it still has to be loaded through ToolSearch, while `sparql_query` no longer does, and more agents look the root term up by SPARQL instead.
- In v0.6.2, with `lookup_term` loaded upfront, ontology agents call it 0.89 times per attempt again (0.22 in v0.6.0). Queries per attempt stay at 4.8, so here it did not replace SPARQL lookups the way it did in v0.4.0: the extra queries are the oard-kg probes below. The other arms move within noise.
- v0.6.3 runs the fewest queries of any release, 706. The ontology corpus falls from 4.8 to 3.5 per attempt, with `rdkg-expand_neurological` from 27 queries to 13 and `rdkg-expand_musculoskeletal` from 12 to 5.

**What every query came to** (count · seconds inside the server, all five arms):

| Outcome | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|
| rows | 739 · 2979s | 723 · 1760s | 691 · 1634s | 720 · 1668s | 733 · 1508s | 663 · 1490s |
| zero rows | 59 · 189s | 35 · 94s | 36 · 113s | 37 · 119s | 42 · 143s | 31 · 57s |
| refused before running | — | 12 · 0s | 10 · 0s | 10 · 0s | 13 · 0s | 4 · 0s |
| stopped at the 15 s scan limit | — | 4 · 61s | 5 · 91s | 13 · 200s | 5 · 77s | 2 · 31s |
| out of memory | 24 · 488s | 0 · 0s | 2 · 39s | 2 · 78s | 2 · 2s | 0 · 0s |
| timed out | 20 · 2400s | 16 · 1055s | 10 · 604s | 8 · 512s | 12 · 754s | 6 · 392s |
| undeclared prefix | 16 · 4s | 4 · 1s | 4 · 1s | 0 · 0s | 0 · 0s | 0 · 0s |
| gateway / rate limit | 0 · 0s | 0 · 0s | 0 · 0s | 0 · 0s | 0 · 0s | 0 · 0s |
| other endpoint error | 2 · 2s | 2 · 1s | 0 · 0s | 1 · 0s | 1 · 0s | 0 · 0s |
| **all queries** | **860 · 6062s** | **796 · 2972s** | **758 · 2482s** | **791 · 2577s** | **808 · 2484s** | **706 · 1970s** |

- **Timeouts fall from 2,400 s to 512 s.** v0.3.0's timeouts each ran the full 120 s. The later releases stop at 60 s, and stop known scan shapes at 15 s. Many of the 60 s timeouts that remain were queries the agent sent with `allow_scan=True`, overriding the stop: 9 of 16 in v0.4.0, 4 of 10 in v0.5.0, 3 of 8 in v0.6.0, 2 of 12 in v0.6.2, 2 of 6 in v0.6.3. Across the three runs, 163 of 180 `allow_scan` queries succeeded, so the override stays.
- **Out-of-memory failures fall from 24 to 0 in v0.4.0**, which refuses 12 such queries in under a second. v0.5.0's two that still reached the endpoint were both in the withheld arm:
  - a gene count over a large VALUES list, in the digcfdekg record;
  - an `?st ?p ?v` probe of digcfdekg's reified statements, in the spoke-okn record.
- **Zero-row queries fall by about 40%** (59 → 35 in v0.4.0, 36 in v0.5.0, 37 in v0.6.0). Nearly all of them carry a `diagnosis`: 32 of 35, 30 of 36, 34 of 37 and 41 of 42.
- **Undeclared prefixes.** v0.3.0's 16 failures are standard prefixes (`xsd:`, `rdf:`, `rdfs:`) and one `bibo:`. v0.4.0 declared prefixes on 437 queries and v0.5.0 on 474. The 4 failures left in each are all `kg:` in a query joining spoke-okn with digcfdekg. Both graphs print a `kg:` prefix, each meaning its own schema namespace, so mcp-okn rightly declined to guess. 0.5.1 resolves such a prefix by the GRAPH block that uses it, and v0.6.0 has no prefix failures.
- **Scan stops rise from 5 to 13 in v0.6.0**, spread over the three full-toolkit cross-graph arms and the ontology corpus. v0.6.0 does not change the scan rule, so these are the agents' query shapes. Timeouts fall again, from 10 to 8.
- **v0.6.2's timeouts rise from 8 to 12.** Ten are in the withheld arm, whose agents never see a join skeleton. The other two are ontology probes of the shape `?a ?p <MONDO_…>` over oard-kg (next table).
- **v0.6.3 has 12 failed queries, the fewest of any run, and none in the ontology corpus.** Five of its six timeouts are in the withheld arm. The sixth is a single-graph `spoke-genelab` query, which with one other 42 s query accounts for most of that arm's rise in server time (96 → 197 s).

| Server total · wall median, per arm | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|
| single | 129s · 37s | 92s · 35s | 100s · 32s | 125s · 26s | 96s · 27s | 197s · 25s |
| cross, KG named | 546s · 42s | 218s · 41s | 189s · 36s | 253s · 32s | 126s · 31s | 163s · 30s |
| cross, KG not named | 448s · 45s | 210s · 41s | 192s · 37s | 149s · 36s | 92s · 32s | 136s · 32s |
| cross, tools withheld | 3462s · 130s | 2170s · 106s | 1755s · 95s | 1768s · 89s | 1710s · 72s | 1234s · 68s |
| ontology | 1505s · 54s | 343s · 43s | 309s · 43s | 319s · 44s | 548s · 52s | 276s · 35s |
| **all five** | **6090s · 47s** | **3033s · 42s** | **2544s · 40s** | **2614s · 36s** | **2572s · 35s** | **2007s · 33s** |

**Wall time falls less than server time.** v0.4.0 halves the time inside the server, but its median wall time falls only from 47 s to 42 s. Per attempt, v0.5.0 spends about 14 s in the server and about 40 s in the model. Most of the remaining wall time is model turns, so from here fewer turns matter more than faster queries. v0.6.0's median wall time is the lowest of the four, 36 s, with server time unchanged: the turns are as many, but each starts from a smaller cache write.

**v0.6.2: faster recipes, but not because agents use the prefilter.** Server time halves in the KG-named arm (253 → 126 s) and falls by 38% with the KG not named (149 → 92 s). Agents rarely run a skeleton as written, though: only 3 of 808 queries carried the `# okn:prefilter` line. The saving may come from the restructured join shapes that agents adapt from the recipes, or from a day's endpoint variance; this run cannot separate the two. The ontology corpus moves the other way, 319 → 548 s. Four of its queries cost 224 s between them: probes such as `?a ?p <MONDO_0004995>` over oard-kg in the two `nde-exact` records, with an unbound predicate, each taking 41–75 s, two of them to the timeout. No v0.6.2 change touches them. The withheld arm's median wall time falls from 89 s to 72 s with its server time flat; its agents never see a join skeleton, so that is the endpoint's day.

**v0.6.3 removes exactly those probes' cost.** Each of the four is a `VALUES` list of disease IRIs feeding `?a ?p ?cond` with the predicate open, the shape v0.6.3 rewrites. Run through the rewrite's own test, 20 of v0.6.2's 808 logged queries qualify, and they took 237 s, 224 s of it in those four. In v0.6.3, 12 of 706 qualify and take 6 s together, none over 1.3 s; the four in the ontology corpus take 2 s. The ontology corpus's server time halves (548 → 276 s) and its median wall time falls from 52 s to 35 s. The full-toolkit cross-graph arms rise (126 → 163 s and 92 → 136 s), back toward v0.6.0's figures; only 8 of their queries take the rewrite, together 4 s, so that rise is the endpoint's day. So is most of the withheld arm's fall (1,710 → 1,234 s): it has 5 timeouts against 10.

![server-time-ontology.svg](server-time-ontology.svg)

## 5. The misses, one by one

v0.6.3's one miss:

- **`spoke-okn`, cross, tools withheld, #1 (F1 0.00).** The right ten rows in the right order, with a gene IRI and a trait IRI added beside the symbol and trait name. The scorer counts a row with extra columns as a different row; the new tier, exact on the requested columns, scores it exact.

v0.6.2's six misses. As in v0.6.0, none is a tool failure:

- **`rdkg-exact_musculoskeletal` #1 and #3 (F1 0.00).** Both expanded through `subclass_of` and submitted 15 rows, where the exact term's answer is the empty table. That makes seven such misses on this record across the six runs, none of them in v0.3.0 or v0.6.3.
- **`rdkg-expand_neurological` #2 and #3 (F1 0.00).** The right 15 rows in the right order, with a gene-IRI column added before the symbol: the miss v0.4.0's #3 made. The scorer finds all five of the key's columns but counts a row with an extra column as a different row.
- **`nde-expand_cardiovascular` #1 (F1 0.93).** The tie at 33 datasets, broken by name instead of by IRI, as in v0.6.0's #1 and #2.
- **`biomarkerkg`, cross, tools withheld, #3 (F1 0.00).** Counts `dcterms:isPartOf` as pathway membership (IL6 56 against the key's 52), the widening v0.6.0's KG-not-named #1 made, and writes accessions as full UniProt IRIs.

v0.6.0's nine misses. In every one, the last query the agent ran returned correct rows:

- **`rdkg-exact_musculoskeletal` #1 and #2 (F1 0.00).** The question says to use the disease term exactly, and that term has no curated phenotypes, so the answer is the empty table. Both attempts saw zero for the exact term, then expanded through `subclass_of` anyway. v0.4.0 did this on two attempts and v0.5.0 on one.
- **`nde-expand_cardiovascular` #1 and #2 (F1 0.93).** The query returned the right rows in the right order. Rows 15 and 16 tie at 33 datasets, and the agent broke the tie by name instead of by IRI as asked.
- **`oard-kg-expand_metabolic` #3 (F1 0.93).** Counted the disease object as a feature, as v0.5.0's #1 did.
- **`ncipidkg`, cross, KG named #2 and KG not named #3 (F1 0.95).** The right ten rows, plus an eleventh tied with the tenth at the cutoff. All six full-toolkit attempts received a `query_template` from `get_schema(match=...)`, and four of them are exact, so the rewritten templates do not separate the misses.
- **`biomarkerkg`, cross, KG not named, #1 (F1 0.00).** Its first answer query matched the key. The agent then counted `dcterms:isPartOf` as pathway membership too, which raises every count.
- **`biomarkerkg`, cross, tools withheld, #3 (F1 0.95).** Nine rows of ten: it stops before a three-way tie at the cutoff that the key breaks by symbol.

v0.5.0's five misses:

- **`oard-kg-expand_metabolic` #1 (F1 0.93).** The agent counts every rdkg `has_phenotype` object, which includes one disease for Fabry (MONDO_0005066, "metabolic disease"), so it reports 94 curated features against the key's 93. The question asks for phenotypic features, and the other two attempts type the object `biolink:PhenotypicFeature`. v0.3.0 and v0.4.0 miss none.
- **`rdkg-exact_musculoskeletal` #3 (F1 0.00).** Attempts 1 and 2 correctly submit an empty table; attempt 3 expands through `subclass_of` and submits 33 rows.
- **`ncipidkg`, cross, tools withheld, #3 (F1 0.70).** The record that v0.3.0, v0.4.0 and v0.5.0 each miss at least once, with two of its three columns right.
- **`prokn`, cross, tools withheld, #1 (F1 0.40) and #3 (F1 0.00).** Wrong compound class and wrong identifier, as described in §2.

v0.4.0's five misses:

- **`rdkg-exact_musculoskeletal` #2 and #3 (F1 0.00).** Both expand through `subclass_of` and submit 15 rows where the answer is the empty table; #1 submits it.
- **`rdkg-expand_neurological` #3 (F1 0.00).** The right 15 rows in the right order, with a gene-IRI column added before the symbol. The scorer finds all five of the key's columns with the right values, but counts a row with an extra column as a different row. v0.3.0 misses this record once too; v0.5.0 and v0.6.0 do not, and v0.6.2 does twice.
- **`ncipidkg`, cross, tools withheld, #2 (F1 0.70).** Two of three columns right, as in v0.5.0.
- **`prokn`, cross, tools withheld, #3 (F1 0.40).** Kept only the compounds typed `schema:Drug` (§2).

§7 lists every miss with the scorer's note, v0.3.0's seven among them.

## 6. Caveats

- **The runs are three weeks apart, on a shared endpoint.** v0.3.0 ran on 2026-10-17, v0.4.0 to v0.6.0 on 2026-11-08, and v0.6.2 and v0.6.3 on 2026-11-09. The federation endpoint's load and caching differ by day, so server seconds are indicative only. The count of failed queries by kind is the steadier measure. Part of the timeout saving is the lower timeout itself, which is by design.
- **Claude Code moved from 2.1.302 to 2.1.319** between v0.3.0 and the later runs. v0.4.0 through v0.6.2 share a CLI version. v0.6.3 ran on 2.1.321, and Claude Code updated itself to 2.1.322 during the withheld arm: 24 of that arm's attempts and the whole ontology arm ran on 2.1.322. The ontology gains in §2 have a cause in the replies themselves (the note's figures quoted, the crosswalk received), but the CLI change is not ruled out.
- **The harness changed between v0.6.2 and v0.6.3** (`submit_csv` wording, a new scoring tier; §1). Two attempts used the resubmission it now invites.
- **v0.6.0's tool loading is a Claude Code behaviour.** `anthropic/alwaysLoad` needs Claude Code 2.1.285 or later. Other MCP clients ignore it, so v0.6.0's cost gain applies to Claude Code.
- **The withheld arm is not tool-for-tool identical.** v0.3.0 withholds 20 of its 23 tools and leaves `sparql_query`, `expand_ontology_term` and `get_valid_contrasts`. v0.4.0 on have 24 tools and withhold 22, leaving the first two. Leaving `get_valid_contrasts` available was a gap in v0.3.0's withhold list, closed here.
- **Reply sizes come from `calls.json`, which caps a logged reply at 32,000 characters.** Every run hit the cap at least once, so v0.3.0's largest replies are understated, and the true reply saving is somewhat larger than shown.
- **The harness's own `queries_errored` metric undercounts v0.4.0 on.** From v0.4.0, mcp-okn returns a failed query as an ordinary reply with an `error` key, not an MCP error. Every failure count here is classified from the calls themselves, the same way for all six runs.
- **One answer key was corrected after the v0.5.0 and v0.6.0 runs, and every run is scored against it.** `oard-kg-expand_metabolic` counted every rdkg `has_phenotype` object, so Fabry disease scored 94 features, one of them a disease. The key now counts only `biolink:PhenotypicFeature` objects, as the question asks, giving 93. The episodes are unchanged; `okn-benchmark rescore` re-judged the stored answers against the rebuilt ground truth, and the v0.4.0 run was scored against the corrected key from the start. The old key would score 10 of the 12 attempts in v0.3.0 through v0.6.0 as misses, among them every v0.3.0 and v0.4.0 attempt; the new one scores 2.
- **0.6.1's own ontology run measured less than v0.6.2 shows.** Its release notes report $7.20 and 3.8 queries per attempt on the ontology corpus (a development run, not kept here); v0.6.2 has $8.15 and 4.8 on the same corpus and the same `lookup_term` code. The difference sits in the oard-kg probes of §4, which neither release touches.
- **n is small.** Twelve records, three attempts each. A difference of one or two attempts in an arm is one or two episodes.

## 7. Every miss

| Study / arm | Run | Record | F1 | Scorer's note |
|---|---:|---:|---:|---:|
| cross, KG named | v0.6.0 | `ncipidkg` #2 | 0.95 | all 3 columns align |
| cross, KG not named | v0.6.0 | `biomarkerkg` #1 | 0.00 | 0/3 columns align; no counterpart for geneSymbol, accession, pathwayCount; rows still differ on the remaining 0 |
| cross, KG not named | v0.6.0 | `ncipidkg` #3 | 0.95 | all 3 columns align |
| cross, tools withheld | v0.3.0 | `biomarkerkg` #3 | 0.00 | 0/3 columns align; no counterpart for geneSymbol, accession, pathwayCount; rows still differ on the remaining 0 |
| cross, tools withheld | v0.3.0 | `ncipidkg` #2 | 0.20 | 0/3 columns align; no counterpart for symbol, protein, variantCount; rows still differ on the remaining 0 |
| cross, tools withheld | v0.3.0 | `ncipidkg` #3 | 0.20 | 0/3 columns align; no counterpart for symbol, protein, variantCount; rows still differ on the remaining 0 |
| cross, tools withheld | v0.3.0 | `pankgraph` #2 | 0.90 | 2/3 columns align; no counterpart for proteinCount; rows match on the remaining 2 |
| cross, tools withheld | v0.4.0 | `ncipidkg` #2 | 0.70 | 2/3 columns align; no counterpart for variantCount; rows match on the remaining 2 |
| cross, tools withheld | v0.4.0 | `prokn` #3 | 0.40 | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on t… |
| cross, tools withheld | v0.5.0 | `ncipidkg` #3 | 0.70 | 2/3 columns align; no counterpart for variantCount; rows match on the remaining 2 |
| cross, tools withheld | v0.5.0 | `prokn` #1 | 0.40 | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on t… |
| cross, tools withheld | v0.5.0 | `prokn` #3 | 0.00 | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on t… |
| cross, tools withheld | v0.6.0 | `biomarkerkg` #3 | 0.95 | all 3 columns align |
| cross, tools withheld | v0.6.2 | `biomarkerkg` #3 | 0.00 | 0/3 columns align; no counterpart for geneSymbol, accession, pathwayCount; rows still differ on the remaining 0 |
| cross, tools withheld | v0.6.3 | `spoke-okn` #1 | 0.00 | all 3 columns align |
| ontology | v0.3.0 | `nde-expand_autoimmune` #2 | 0.33 | 0/3 columns align; no counterpart for conditionName, condition, datasetCount; rows still differ on the remaining 0 |
| ontology | v0.3.0 | `pankgraph-expand_hormonesecretion` #1 | 0.13 | 1/4 columns align; no counterpart for symbol, contrastCount, maxAbsLog2FC; rows match on the remaining 1 |
| ontology | v0.3.0 | `rdkg-expand_neurological` #1 | 0.80 | 1/5 columns align; no counterpart for geneSymbol, phenotypeCount, contrastCount, maxAbsLog2FC; rows match on the remaini… |
| ontology | v0.4.0 | `rdkg-exact_musculoskeletal` #2 | 0.00 |  |
| ontology | v0.4.0 | `rdkg-exact_musculoskeletal` #3 | 0.00 |  |
| ontology | v0.4.0 | `rdkg-expand_neurological` #3 | 0.00 | all 5 columns align |
| ontology | v0.5.0 | `oard-kg-expand_metabolic` #1 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | v0.5.0 | `rdkg-exact_musculoskeletal` #3 | 0.00 |  |
| ontology | v0.6.0 | `nde-expand_cardiovascular` #1 | 0.93 | 1/3 columns align; no counterpart for conditionName, condition; rows match on the remaining 1 |
| ontology | v0.6.0 | `nde-expand_cardiovascular` #2 | 0.93 | 1/3 columns align; no counterpart for conditionName, condition; rows match on the remaining 1 |
| ontology | v0.6.0 | `oard-kg-expand_metabolic` #3 | 0.93 | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| ontology | v0.6.0 | `rdkg-exact_musculoskeletal` #1 | 0.00 |  |
| ontology | v0.6.0 | `rdkg-exact_musculoskeletal` #2 | 0.00 |  |
| ontology | v0.6.2 | `nde-expand_cardiovascular` #1 | 0.93 | 1/3 columns align; no counterpart for conditionName, condition; rows match on the remaining 1 |
| ontology | v0.6.2 | `rdkg-exact_musculoskeletal` #1 | 0.00 |  |
| ontology | v0.6.2 | `rdkg-exact_musculoskeletal` #3 | 0.00 |  |
| ontology | v0.6.2 | `rdkg-expand_neurological` #2 | 0.00 | all 5 columns align |
| ontology | v0.6.2 | `rdkg-expand_neurological` #3 | 0.00 | all 5 columns align |

## 8. Per record

Exact attempts, then queries per attempt (attempt 1 · 2 · 3 = total).

### Single graph

| Record | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 | queries v0.3.0 | queries v0.4.0 | queries v0.5.0 | queries v0.6.0 | queries v0.6.2 | queries v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·3·5 = 10 | 3·2·3 = 8 | 2·3·3 = 8 | 3·5·2 = 10 | 3·3·3 = 9 | 3·2·2 = 7 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·3·3 = 8 | 3·2·2 = 7 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·2·2 = 7 | 3·2·3 = 8 | 3·2·3 = 8 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·3·2 = 8 | 3·3·3 = 9 | 3·3·3 = 9 | 3·3·3 = 9 | 3·3·3 = 9 | 3·2·3 = 8 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 4·2·4 = 10 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·3·3 = 8 | 2·3·3 = 8 |
| `nde` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1·1·2 = 4 | 1·2·2 = 5 | 3·2·1 = 6 | 1·1·1 = 3 | 2·2·1 = 5 | 1·2·1 = 4 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 3·2·3 = 8 | 3·3·2 = 8 | 3·4·3 = 10 | 2·3·2 = 7 | 2·2·2 = 6 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 4·4·3 = 11 | 3·3·3 = 9 | 3·3·3 = 9 | 3·3·3 = 9 | 2·2·2 = 6 | 3·3·3 = 9 |
| `prokn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 4·2·3 = 9 | 4·3·3 = 10 | 3·3·3 = 9 | 3·3·2 = 8 | 2·4·2 = 8 | 3·2·3 = 8 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·3·3 = 9 | 4·5·4 = 13 | 5·4·4 = 13 | 5·5·4 = 14 | 3·5·4 = 12 | 2·2·1 = 5 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·3 = 7 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 4·3·3 = 10 | 3·2·3 = 8 | 3·3·2 = 8 | 2·4·2 = 8 | 3·3·3 = 9 | 2·3·3 = 8 |

### Cross graph, KG named

| Record | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 | queries v0.3.0 | queries v0.4.0 | queries v0.5.0 | queries v0.6.0 | queries v0.6.2 | queries v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·4·2 = 9 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 6·3·4 = 13 | 3·3·4 = 10 | 3·3·3 = 9 | 4·5·7 = 16 | 5·5·4 = 14 | 5·9·6 = 20 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 6·3·2 = 11 | 4·5·5 = 14 | 4·3·4 = 11 | 2·3·3 = 8 | 3·3·3 = 9 | 3·2·4 = 9 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 7·4·9 = 20 | 4·3·3 = 10 | 3·4·3 = 10 | 5·5·5 = 15 | 4·3·5 = 12 | 3·4·4 = 11 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 | 3/3 | 2·2·5 = 9 | 4·3·3 = 10 | 3·5·2 = 10 | 3·3·3 = 9 | 7·3·5 = 15 | 2·2·3 = 7 |
| `nde` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·3·2 = 8 | 2·3·3 = 8 | 2·1·2 = 5 | 4·3·3 = 10 | 4·2·3 = 9 | 2·3·2 = 7 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1·2·1 = 4 | 1·2·1 = 4 | 1·1·1 = 3 | 3·2·2 = 7 | 1·1·1 = 3 | 3·2·1 = 6 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 4·3·3 = 10 | 5·3·4 = 12 | 2·3·3 = 8 | 2·2·3 = 7 | 4·3·2 = 9 | 2·3·3 = 8 |
| `prokn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 | 3·2·3 = 8 | 3·2·2 = 7 | 2·2·2 = 6 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·5·4 = 12 | 2·4·3 = 9 | 3·3·4 = 10 | 4·4·5 = 13 | 5·3·5 = 13 | 3·2·3 = 8 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·1·1 = 3 | 1·1·1 = 3 | 2·2·2 = 6 | 1·2·2 = 5 | 2·2·2 = 6 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·2·2 = 7 | 3·3·3 = 9 | 3·3·3 = 9 | 2·2·2 = 6 | 4·2·2 = 8 | 2·2·2 = 6 |

### Cross graph, KG not named

| Record | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 | queries v0.3.0 | queries v0.4.0 | queries v0.5.0 | queries v0.6.0 | queries v0.6.2 | queries v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 | 3/3 | 3·4·4 = 11 | 3·4·4 = 11 | 5·4·5 = 14 | 7·5·7 = 19 | 5·4·4 = 13 | 4·5·4 = 13 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 5·10·2 = 17 | 4·4·4 = 12 | 4·4·4 = 12 | 4·4·5 = 13 | 3·5·2 = 10 | 4·3·3 = 10 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 7·7·7 = 21 | 4·3·4 = 11 | 4·4·4 = 12 | 3·6·4 = 13 | 4·3·4 = 11 | 3·4·3 = 10 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 | 3/3 | 4·4·4 = 12 | 4·3·3 = 10 | 3·2·3 = 8 | 5·3·3 = 11 | 3·3·4 = 10 | 3·3·3 = 9 |
| `nde` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 3·2·2 = 7 | 2·2·2 = 6 | 2·2·1 = 5 | 1·4·3 = 8 | 1·1·1 = 3 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1·3·1 = 5 | 2·1·3 = 6 | 1·3·3 = 7 | 3·2·2 = 7 | 2·2·2 = 6 | 2·2·2 = 6 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 2·2·2 = 6 | 2·2·2 = 6 | 3·3·2 = 8 | 5·2·4 = 11 | 2·4·4 = 10 |
| `prokn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·1·1 = 4 | 1·1·1 = 3 | 1·1·1 = 3 | 2·2·2 = 6 | 2·2·1 = 5 | 1·1·2 = 4 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·8·4 = 15 | 7·3·4 = 14 | 7·3·3 = 13 | 3·5·3 = 11 | 3·3·4 = 10 | 3·2·2 = 7 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 2·1·1 = 4 | 1·1·1 = 3 | 1·2·2 = 5 | 1·1·1 = 3 | 2·1·1 = 4 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·3·2 = 7 | 3·2·2 = 7 | 2·2·3 = 7 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |

### Cross graph, tools withheld

| Record | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 | queries v0.3.0 | queries v0.4.0 | queries v0.5.0 | queries v0.6.0 | queries v0.6.2 | queries v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 11·5·8 = 24 | 8·7·8 = 23 | 8·8·10 = 26 | 8·6·8 = 22 | 8·8·8 = 24 | 7·7·8 = 22 |
| `biomarkerkg` | 2/3 | 3/3 | 3/3 | 2/3 | 2/3 | 3/3 | 15·12·16 = 43 | 20·15·12 = 47 | 13·14·15 = 42 | 12·13·11 = 36 | 16·13·15 = 44 | 11·17·10 = 38 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 15·13·9 = 37 | 14·11·11 = 36 | 7·11·12 = 30 | 13·8·10 = 31 | 12·11·9 = 32 | 9·10·12 = 31 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 9·7·9 = 25 | 9·19·10 = 38 | 8·10·9 = 27 | 9·9·8 = 26 | 9·12·11 = 32 | 11·9·9 = 29 |
| `ncipidkg` | 1/3 | 2/3 | 2/3 | 3/3 | 3/3 | 3/3 | 10·15·9 = 34 | 12·16·18 = 46 | 10·14·19 = 43 | 16·7·9 = 32 | 7·12·11 = 30 | 13·7·15 = 35 |
| `nde` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 4·4·5 = 13 | 6·5·10 = 21 | 9·7·8 = 24 | 9·7·5 = 21 | 7·8·7 = 22 | 5·4·9 = 18 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 8·9·7 = 24 | 15·10·8 = 33 | 7·5·7 = 19 | 10·6·9 = 25 | 8·8·8 = 24 | 8·9·6 = 23 |
| `pankgraph` | 2/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 10·15·18 = 43 | 12·10·13 = 35 | 13·12·14 = 39 | 15·11·8 = 34 | 12·18·12 = 42 | 13·16·13 = 42 |
| `prokn` | 3/3 | 2/3 | 1/3 | 3/3 | 3/3 | 3/3 | 8·9·10 = 27 | 5·9·8 = 22 | 6·7·8 = 21 | 9·8·8 = 25 | 8·5·8 = 21 | 7·7·6 = 20 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 10·7·9 = 26 | 8·9·5 = 22 | 4·5·4 = 13 | 5·8·6 = 19 | 9·9·7 = 25 | 4·7·6 = 17 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 6·11·6 = 23 | 8·7·7 = 22 | 9·7·5 = 21 | 5·6·5 = 16 | 9·8·7 = 24 | 8·5·7 = 20 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2/3 | 5·5·6 = 16 | 4·4·9 = 17 | 10·5·6 = 21 | 4·6·6 = 16 | 4·6·6 = 16 | 5·4·5 = 14 |

### Ontology

| Record | v0.3.0 | v0.4.0 | v0.5.0 | v0.6.0 | v0.6.2 | v0.6.3 | queries v0.3.0 | queries v0.4.0 | queries v0.5.0 | queries v0.6.0 | queries v0.6.2 | queries v0.6.3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `nde-exact_autoimmune` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 7·3·8 = 18 | 3·2·2 = 7 | 3·3·1 = 7 | 3·3·2 = 8 | 2·4·7 = 13 | 3·4·4 = 11 |
| `nde-exact_cardiovascular` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 8·7·6 = 21 | 3·2·3 = 8 | 4·2·3 = 9 | 5·4·3 = 12 | 5·6·7 = 18 | 3·4·5 = 12 |
| `nde-expand_autoimmune` | 2/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·3 = 7 | 1·1·2 = 4 | 1·1·2 = 4 | 2·1·3 = 6 | 2·4·3 = 9 | 1·2·4 = 7 |
| `nde-expand_cardiovascular` | 3/3 | 3/3 | 3/3 | 1/3 | 2/3 | 3/3 | 2·2·2 = 6 | 2·1·2 = 5 | 2·1·2 = 5 | 2·2·2 = 6 | 1·2·1 = 4 | 3·1·3 = 7 |
| `oard-kg-exact_metabolic` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 6·7·8 = 21 | 5·4·2 = 11 | 3·3·6 = 12 | 4·7·5 = 16 | 5·5·3 = 13 | 2·3·3 = 8 |
| `oard-kg-expand_metabolic` | 3/3 | 3/3 | 2/3 | 2/3 | 3/3 | 3/3 | 4·4·5 = 13 | 3·4·9 = 16 | 4·4·4 = 12 | 7·4·2 = 13 | 3·5·6 = 14 | 3·2·2 = 7 |
| `pankgraph-exact_hormonesecretion` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·4·5 = 12 | 3·4·3 = 10 | 3·4·3 = 10 | 4·6·4 = 14 | 3·4·3 = 10 | 4·3·3 = 10 |
| `pankgraph-expand_hormonesecretion` | 2/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3·4·4 = 11 | 3·4·4 = 11 | 3·4·3 = 10 | 5·5·4 = 14 | 3·5·2 = 10 | 3·4·5 = 12 |
| `rdkg-exact_musculoskeletal` | 3/3 | 1/3 | 2/3 | 1/3 | 1/3 | 3/3 | 3·5·4 = 12 | 3·4·2 = 9 | 3·3·3 = 9 | 6·4·3 = 13 | 4·4·4 = 12 | 3·4·4 = 11 |
| `rdkg-exact_neurological` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 12·16·14 = 42 | 9·11·8 = 28 | 11·13·14 = 38 | 13·10·9 = 32 | 8·8·14 = 30 | 8·7·9 = 24 |
| `rdkg-expand_musculoskeletal` | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 2·2·3 = 7 | 2·2·2 = 6 | 5·1·3 = 9 | 4·6·5 = 15 | 9·2·1 = 12 | 3·1·1 = 5 |
| `rdkg-expand_neurological` | 2/3 | 2/3 | 3/3 | 3/3 | 1/3 | 3/3 | 17·11·7 = 35 | 8·10·8 = 26 | 10·8·8 = 26 | 8·6·9 = 23 | 11·9·7 = 27 | 5·4·4 = 13 |

## Rebuilding

```
uv run python results-opus-v030-v063/build_stats.py        # every table above, from the runs
uv run python results-opus-v030-v063/build_comparison.py   # the sixteen SVGs
./results-opus-v030-v063/build_png.sh                      # 2x PNG copies
uv run python results-opus-v030-v063/build_html.py         # SUMMARY.html
```
