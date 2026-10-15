# Benchmark results

## What was run

- **Corpus** — `benchmarks-cross` (12 questions)
- **Model** — `claude-haiku-4-5` (requested as `haiku`)
- **Effort** — default
- **Attempts** — 3 per question
- **Agent** — Claude Code `2.1.259` · `2.1.260`
- **Answer keys** — QLever via `https://apps.okn.us/federation/sparql`
- **Execution** — strictly serial; timings are meaningless under contention

Each question gives the agent a prose description and asks it to return the
answer as CSV. That CSV is scored against a SPARQL query.

3 conditions are compared:

| Condition | What the agent has | Graph named in the prompt |
|---|---|---|
| *mcp-okn, all tools · KG named* | the mcp-okn toolkit | yes |
| *mcp-okn, all tools · KG not named* | the mcp-okn toolkit | no |
| *mcp-okn, all tools minus 20 tools · KG named* | the mcp-okn toolkit, without `create_chat_transcript`, `create_reproducibility_record`, `describe_kg`, `find_context_sources`, `find_crosswalks`, `get_join_strategy`, `get_kg_version`, `get_query_log`, `get_schema`, `get_server_info`, `get_skipped_queries`, `list_crosswalks`, `list_kgs`, `point_to_s2`, `probe_namespaces`, `reset_query_log`, `sparql_to_mermaid`, `spatial_bridge`, `taxon_overlap`, `visualize_schema` | yes |

There is no SPARQL-only floor here, deliberately. That arm has to be handed
the list of graph shortnames before it can form a legal query at all, and
given the list it recognizes the target rather than choosing it — so it
always names the graph and cannot sit on both sides of the KG axis. The
full toolkit is the reference instead.

The ablated arms are the same runs with named tools withheld at the proxy,
so **all tools − withheld** is what those tools were worth. A withheld tool
is refused on call as well as hidden from the tool list, and any attempt to
reach one anyway is recorded.

Withholding a tool is not the same as withholding what it does: this server
returns its whole graph catalog in an ordinary error reply, which is a
working replacement for the graph listing an ablation removes. Guarded arms
therefore also strip graph names the agent has not already used from replies
and tool descriptions, and every cut is counted below.

**KG named − KG not named** is what naming the graph saves, read within one
toolkit.

## Did it get the right answer?

Each question was attempted several times. *Always* counts questions
that passed every attempt; *ever* counts those that passed at least
once. The gap between them is flakiness — and a flaky question is
usually telling you about the question, not about the server.

*Timed out* counts attempts killed at the 900s agent timeout
having submitted nothing. Those are not wrong answers — they never reached
a verdict — but they still score as non-exact, so a condition with a
high count is reporting reliability as much as accuracy.

| Condition | Questions | Attempts each | Always | Ever | Success rate | Flaky | Timed out |
|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 12 | 3 | 4/12 (33%) | 12/12 (100%) | 64% | 8 | — |
| mcp-okn, all tools · KG not named | 12 | 3 | 3/12 (25%) | 10/12 (83%) | 53% | 7 | 2 |
| mcp-okn, all tools minus 20 tools · KG named | 12 | 3 | 0/12 (0%) | 9/12 (75%) | 36% | 9 | — |

## How hard did it have to work?

*Server time* is measured inside the server under test; *agent time* is the
rest of the wall clock, which is the model thinking.

| Condition | Queries | Failed queries | Distinct tools | Wall | Server | Agent |
|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 141.0 | 2.3 | 8 | 2182s | 936s | 1246s |
| mcp-okn, all tools · KG not named | 183.3 | 0.3 | 9 | 2721s | 877s | 1844s |
| mcp-okn, all tools minus 20 tools · KG named | 313.7 | 3.3 | 3 | 4081s | 2284s | 1797s |

## Which tools did it actually call?

A tool that is never called contributes nothing, whatever the scores say.

| Condition | Tools called | Withheld |
|---|---|---|
| mcp-okn, all tools · KG named | `sparql_query` ×141.0, `get_schema` ×24.0, `submit_csv` ×12.0, `describe_kg` ×10.0, `list_kgs` ×8.7, `probe_namespaces` ×7.0, `get_join_strategy` ×1.0, `find_crosswalks` ×0.7 | — |
| mcp-okn, all tools · KG not named | `sparql_query` ×183.3, `get_schema` ×27.3, `list_kgs` ×12.0, `submit_csv` ×11.3, `describe_kg` ×10.7, `probe_namespaces` ×8.3, `get_join_strategy` ×3.0, `find_crosswalks` ×1.3, `find_context_sources` ×0.7 | — |
| mcp-okn, all tools minus 20 tools · KG named | `sparql_query` ×313.7, `submit_csv` ×13.0, `expand_ontology_term` ×0.3 | `create_chat_transcript`, `create_reproducibility_record`, `describe_kg`, `find_context_sources`, `find_crosswalks`, `get_join_strategy`, `get_kg_version`, `get_query_log`, `get_schema`, `get_server_info`, `get_skipped_queries`, `list_crosswalks`, `list_kgs`, `point_to_s2`, `probe_namespaces`, `reset_query_log`, `sparql_to_mermaid`, `spatial_bridge`, `taxon_overlap`, `visualize_schema` |

The leak guard cut graph names out of a reply:

| Condition | Tool | Replies cut |
|---|---|---|
| mcp-okn, all tools minus 20 tools · KG named | `sparql_query` | 206 |

> Each of these was a route back to the capability the ablation removed.
> A tool here that you meant to keep as a router wants `--leak-exempt`.

## Why the misses missed

| Condition | Question | Diagnosis |
|---|---|---|
| mcp-okn, all tools · KG named | `biobricks-aopwiki_cross` | 0/3 columns align; no counterpart for symbol, gene, assayCount; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG named | `digcfdekg_cross` | all 4 column names match; values differ in weight; rows match on the remaining 3 |
| mcp-okn, all tools · KG named | `gene-expression-atlas-okn_cross` | 1/5 columns align; no counterpart for symbol, atlasGene, log2fc, adjPValue; rows match on the remaining 1 |
| mcp-okn, all tools · KG named | `oard-kg_cross` | 3/4 columns align; no counterpart for diseaseName; rows match on the remaining 3 |
| mcp-okn, all tools · KG named | `pankgraph_cross` | 2/3 columns align; no counterpart for proteinCount; rows match on the remaining 2 |
| mcp-okn, all tools · KG named | `prokn_cross` | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG named | `rdkg_cross` | 0/4 columns align; no counterpart for phenotypeName, phenotype, totalSampleSize, logOddsRatio; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `biobricks-aopwiki_cross` | 0/3 columns align; no counterpart for symbol, gene, assayCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `biomarkerkg_cross` | 0/3 columns align; no counterpart for geneSymbol, accession, pathwayCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `digcfdekg_cross` | 0/4 columns align; no counterpart for geneSymbol, gene, diseaseEntryCount; values differ in weight; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `ncipidkg_cross` | 0/3 columns align; no counterpart for symbol, protein, variantCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `nde_cross` | 3/4 columns align; no counterpart for diseaseName; rows match on the remaining 3 |
| mcp-okn, all tools minus 20 tools · KG named | `oard-kg_cross` | 0/4 columns align; no counterpart for diseaseName, disease, biomarkerCount, phenotypeCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `pankgraph_cross` | 0/3 columns align; no counterpart for processName, process, proteinCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `prokn_cross` | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `rdkg_cross` | 0/4 columns align; no counterpart for phenotypeName, phenotype, totalSampleSize, logOddsRatio; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `spoke-genelab_cross` | 0/3 columns align; no counterpart for structure, spaceflightAssayCount, otherAssayCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | `spoke-okn_cross` | 0/3 columns align; no counterpart for geneSymbol, traitName; values differ in weight; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | `biobricks-aopwiki_cross` | 0/3 columns align; no counterpart for symbol, gene, assayCount; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | `digcfdekg_cross` | 0/4 columns align; no counterpart for geneSymbol, gene, diseaseEntryCount; values differ in weight; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | `gene-expression-atlas-okn_cross` | 0/5 columns align; no counterpart for symbol, atlasGene, log2fc, adjPValue, isletDirection; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | `nde_cross` | 0/4 columns align; no counterpart for diseaseName, disease, datasetCount, treatingCompoundCount; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | `pankgraph_cross` | 2/3 columns align; no counterpart for proteinCount; rows match on the remaining 2 |
| mcp-okn, all tools · KG not named | `prokn_cross` | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | `rdkg_cross` | 0/4 columns align; no counterpart for phenotypeName, phenotype, totalSampleSize, logOddsRatio; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | `spoke-okn_cross` | 0/3 columns align; no counterpart for geneSymbol, traitName; values differ in weight; rows still differ on the remaining 0 |

> Rows are compared whole, so an answer that finds the right rows and
> differs on a single field scores the same zero as a failed query.
> Read those as a question the prompt underdetermines, not as a
> capability gap.

## What made a difference

| Question | Setting | | | Change |
|---|---|---|---|---|
| What do these 20 tools add? | mcp-okn, KG named | withheld 36% | all tools 64% | **+28%** |
| What is naming the KG worth? | mcp-okn, all tools | KG not named 53% | KG named 64% | **+11%** |

## Question by question

Which question moved is invisible in the aggregates, and on a small
corpus it is most of the information.

### `biobricks-aopwiki_cross`

> For the key event titled "Epithelial Mesenchymal Transition", take the human genes it names as targets, and count for each how many distinct assays whose first experimental group is spaceflight and whose second experimental group is ground control report that gene as differentially expressed with an adjusted p-value at or below 0.05. Return gene symbol, gene IRI, and assay count for the top 10 by descending assay count, breaking ties alphabetically by gene symbol and then by gene IRI.

Answered by `biobricks-aopwiki`, `spoke-genelab`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 1/3 ⚠ | ✗ | 0.63 | 11.3 | `sparql_query` ×11.3, `describe_kg` ×2, `get_schema` ×2, `submit_csv` ×1, `list_kgs` ×0.7 | 132s | 25s | 0/3 columns align; no counterpart for symbol, gene, assayCount; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | 2/3 ⚠ | ✗ | 0.97 | 11 | `sparql_query` ×11, `get_schema` ×2.3, `describe_kg` ×2, `list_kgs` ×1, `submit_csv` ×1 | 140s | 37s | 0/3 columns align; no counterpart for symbol, gene, assayCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | 2/3 ⚠ | ✗ | 0.97 | 32.3 | `sparql_query` ×32.3, `submit_csv` ×1 | 541s | 361s | 0/3 columns align; no counterpart for symbol, gene, assayCount; rows still differ on the remaining 0 |

_The answer key itself runs in 0.7s — the floor any agent query is judged against._

### `biomarkerkg_cross`

> Among proteins recorded both as a clinical biomarker diagnostic for some disease — as opposed to indicating risk, prognosis or ongoing status — and as the target of a key event in an adverse outcome pathway, return the 10 that appear in the most distinct adverse outcome pathways. Return gene symbol, protein accession, and pathway count, ordered by descending pathway count, then alphabetically by gene symbol, then by accession to break ties.

Answered by `biomarkerkg`, `biobricks-aopwiki`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 2/3 ⚠ | ✗ | 0.67 | 15.7 | `sparql_query` ×15.7, `get_schema` ×2, `submit_csv` ×1, `describe_kg` ×0.7, `find_crosswalks` ×0.7, `list_kgs` ×0.7, `get_join_strategy` ×0.3 | 413s | 285s |  |
| mcp-okn, all tools · KG not named | 3/3 | ✓ | 1.00 | 18.3 | `sparql_query` ×18.3, `get_schema` ×2.7, `describe_kg` ×1.3, `list_kgs` ×1, `submit_csv` ×1, `find_crosswalks` ×0.7, `probe_namespaces` ×0.7, `get_join_strategy` ×0.3 | 221s | 68s |  |
| mcp-okn, all tools minus 20 tools · KG named | 1/3 ⚠ | ✗ | 0.37 | 49.7 | `sparql_query` ×49.7, `submit_csv` ×1 | 458s | 191s | 0/3 columns align; no counterpart for geneSymbol, accession, pathwayCount; rows still differ on the remaining 0 |

_The answer key itself runs in 0.7s — the floor any agent query is judged against._

### `digcfdekg_cross`

> For genes tied to the trait retinitis pigmentosa by a weighted gene-to-trait association, and that a rare-disease catalogue also links to at least one disease entry, return the top 10 by descending association weight — the numeric score attached to the gene-to-trait link. Return gene symbol, gene IRI, weight, and the number of distinct disease entries that catalogue links the gene to, breaking ties alphabetically by gene symbol and then by gene IRI.

Answered by `digcfdekg`, `rdkg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 1/3 ⚠ | ✗ | 0.53 | 6.7 | `sparql_query` ×6.7, `get_schema` ×2, `probe_namespaces` ×1, `submit_csv` ×1, `describe_kg` ×0.7, `get_join_strategy` ×0.3, `list_kgs` ×0.3 | 75s | 16s | all 4 column names match; values differ in weight; rows match on the remaining 3 |
| mcp-okn, all tools · KG not named | 2/3 ⚠ | ✗ | 0.67 | 13.3 | `sparql_query` ×13.3, `get_schema` ×2, `list_kgs` ×1, `submit_csv` ×1, `describe_kg` ×0.7 | 178s | 79s | 0/4 columns align; no counterpart for geneSymbol, gene, diseaseEntryCount; values differ in weight; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | 0/3 | ✗ | 0.13 | 32.7 | `sparql_query` ×32.7, `submit_csv` ×1 | 398s | 245s | 0/4 columns align; no counterpart for geneSymbol, gene, diseaseEntryCount; values differ in weight; rows still differ on the remaining 0 |

_The answer key itself runs in 0.4s — the floor any agent query is judged against._

### `gene-expression-atlas-okn_cross`

> For the study with accession E-MTAB-5477, take its differential-expression results with an adjusted p-value at or below 0.05, and keep the genes that a separate source also records as up- or down-regulated in type 1 diabetes in pancreatic beta cells. Return gene symbol, the gene IRI that the study's own results point at, log2 fold change, adjusted p-value, and that recorded direction of change in beta cells, for the top 10 by descending log2 fold change, breaking ties alphabetically by gene symbol and then by that gene IRI.

Answered by `gene-expression-atlas-okn`, `pankgraph`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 1/3 ⚠ | ✗ | 0.50 | 26.7 | `sparql_query` ×26.7, `get_schema` ×2, `submit_csv` ×1, `describe_kg` ×0.7, `list_kgs` ×0.7, `probe_namespaces` ×0.7 | 283s | 115s | 1/5 columns align; no counterpart for symbol, atlasGene, log2fc, adjPValue; rows match on the remaining 1 |
| mcp-okn, all tools · KG not named | 1/3 ⚠ | ✗ | 0.33 | 29.7 | `sparql_query` ×29.7, `get_schema` ×2, `list_kgs` ×1, `submit_csv` ×1, `describe_kg` ×0.3, `find_context_sources` ×0.3, `probe_namespaces` ×0.3 | 228s | 41s | 0/5 columns align; no counterpart for symbol, atlasGene, log2fc, adjPValue, isletDirection; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | 1/3 ⚠ | ✗ | 0.33 | 43.7 | `sparql_query` ×43.7, `submit_csv` ×1.3 | 522s | 318s |  |

_The answer key itself runs in 0.9s — the floor any agent query is judged against._

### `ncipidkg_cross`

> Among proteins that take part — on either side — in a curated protein-to-protein signaling relationship annotated with the biological process protein ubiquitination, return the 10 carrying the most distinct annotated natural sequence variants on record elsewhere. Identify each protein by the accession it carries in the signaling graph, and count only the variants recorded against THAT accession: the signaling graph records many participants under a secondary or TrEMBL accession, and the same protein's canonical entry may carry variants under a different one. Do not follow an accession alias to attribute another entry's variants to the participant — an alias is a route between graphs, not the protein. Return protein symbol, protein IRI, and variant count, ordered by descending variant count, then alphabetically by protein symbol, then by protein IRI to break ties.

Answered by `ncipidkg`, `prokn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 14.3 | `sparql_query` ×14.3, `get_schema` ×2, `list_kgs` ×1, `submit_csv` ×1, `probe_namespaces` ×0.3 | 217s | 124s |  |
| mcp-okn, all tools · KG not named | 1/3 ⚠ | ✗ | 0.33 | 33.7 | `sparql_query` ×33.7, `get_schema` ×2.3, `list_kgs` ×1, `submit_csv` ×0.7, `describe_kg` ×0.3, `get_join_strategy` ×0.3, `probe_namespaces` ×0.3 | 426s | 190s | agent timed out after 900.0s |
| mcp-okn, all tools minus 20 tools · KG named | 0/3 | ✗ | 0.04 | 29 | `sparql_query` ×29, `submit_csv` ×1, `expand_ontology_term` ×0.3 | 529s | 304s | 0/3 columns align; no counterpart for symbol, protein, variantCount; rows still differ on the remaining 0 |

_The answer key itself runs in 0.3s — the floor any agent query is judged against._

### `nde_cross`

> List all diseases that are both the recorded health condition of at least one catalogued research dataset and treated by at least one compound. Match the two sides on the disease term ITSELF: the dataset catalogue records health conditions under several disease vocabularies, and a dataset counts only where it records the disease under the same term the treatment side uses. Do not bridge to an equivalent term in another vocabulary, and do not expand to subtypes — an equivalent or narrower term is a different disease for this question. Return disease name, disease IRI, the number of distinct datasets, and the number of distinct treating compounds, ordered by descending dataset count, then descending compound count, then alphabetically by disease name to break ties.

Answered by `nde`, `spoke-okn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 4 | `sparql_query` ×4, `get_schema` ×2, `probe_namespaces` ×2, `list_kgs` ×1, `submit_csv` ×1 | 60s | 5s |  |
| mcp-okn, all tools · KG not named | 1/3 ⚠ | ✗ | 0.33 | 9 | `sparql_query` ×9, `get_schema` ×4, `probe_namespaces` ×3, `list_kgs` ×1, `submit_csv` ×0.7, `describe_kg` ×0.3 | 449s | 30s | 0/4 columns align; no counterpart for diseaseName, disease, datasetCount, treatingCompoundCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | 2/3 ⚠ | ✗ | 0.96 | 12 | `sparql_query` ×12, `submit_csv` ×1 | 112s | 50s | 3/4 columns align; no counterpart for diseaseName; rows match on the remaining 3 |

_The answer key itself runs in 0.4s — the floor any agent query is judged against._

### `oard-kg_cross`

> Among diseases that have both curated biomarkers recorded as diagnostic for them and electronic-health-record-derived associations to phenotypic features, return the 10 with the most distinct diagnostic biomarkers. Return disease name, disease IRI, biomarker count, and the number of distinct associated phenotypic features, ordered by descending biomarker count, then descending phenotype count, then alphabetically by disease name to break ties.

Answered by `oard-kg`, `biomarkerkg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 2/3 ⚠ | ✗ | 0.97 | 3.3 | `sparql_query` ×3.3, `probe_namespaces` ×2.3, `get_schema` ×2, `submit_csv` ×1, `list_kgs` ×0.7 | 66s | 17s | 3/4 columns align; no counterpart for diseaseName; rows match on the remaining 3 |
| mcp-okn, all tools · KG not named | 3/3 | ✓ | 1.00 | 1 | `get_schema` ×2, `describe_kg` ×1.3, `probe_namespaces` ×1.3, `list_kgs` ×1, `sparql_query` ×1, `submit_csv` ×1 | 45s | 7s |  |
| mcp-okn, all tools minus 20 tools · KG named | 2/3 ⚠ | ✗ | 0.83 | 22.3 | `sparql_query` ×22.3, `submit_csv` ×1 | 346s | 225s | 0/4 columns align; no counterpart for diseaseName, disease, biomarkerCount, phenotypeCount; rows still differ on the remaining 0 |

_The answer key itself runs in 0.4s — the floor any agent query is judged against._

### `pankgraph_cross`

> For the pancreatic-islet gene GCK, list the biological processes it is functionally annotated with, and for each report how many distinct proteins a separate source records as involved in that same process. Return process name, process IRI, and protein count for the top 10 by descending protein count, breaking ties alphabetically by process name and then by process IRI.

Answered by `pankgraph`, `prokn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 2/3 ⚠ | ✗ | 0.93 | 12.3 | `sparql_query` ×12.3, `get_schema` ×2, `submit_csv` ×1, `list_kgs` ×0.7, `describe_kg` ×0.3, `probe_namespaces` ×0.3 | 142s | 42s | 2/3 columns align; no counterpart for proteinCount; rows match on the remaining 2 |
| mcp-okn, all tools · KG not named | 2/3 ⚠ | ✗ | 0.67 | 11 | `sparql_query` ×11, `get_schema` ×1.7, `list_kgs` ×1, `submit_csv` ×1, `probe_namespaces` ×0.3 | 128s | 35s | 2/3 columns align; no counterpart for proteinCount; rows match on the remaining 2 |
| mcp-okn, all tools minus 20 tools · KG named | 1/3 ⚠ | ✗ | 0.33 | 7.7 | `sparql_query` ×7.7, `submit_csv` ×1 | 66s | 12s | 0/3 columns align; no counterpart for processName, process, proteinCount; rows still differ on the remaining 0 |

_The answer key itself runs in 0.4s — the floor any agent query is judged against._

### `prokn_cross`

> Among chemicals recorded as detected at monitored locations and also present in a curated compound catalogue that is matched to them by chemical structure, return the 10 detected at the most distinct locations. Return chemical name, the shared structure identifier, molecular weight, and location count, ordered by descending location count, then alphabetically by chemical name, then by structure identifier to break ties.

Answered by `prokn`, `spoke-okn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 1/3 ⚠ | ✗ | 0.33 | 25.3 | `sparql_query` ×25.3, `describe_kg` ×2, `get_schema` ×2, `list_kgs` ×1, `submit_csv` ×1, `get_join_strategy` ×0.3 | 459s | 268s | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | 0/3 | ✗ | 0.00 | 37.7 | `sparql_query` ×37.7, `get_join_strategy` ×2.3, `get_schema` ×2.3, `describe_kg` ×1, `list_kgs` ×1, `submit_csv` ×1, `find_crosswalks` ×0.7, `find_context_sources` ×0.3 | 512s | 272s | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | 0/3 | ✗ | 0.27 | 22.3 | `sparql_query` ×22.3, `submit_csv` ×1 | 366s | 246s | 0/4 columns align; no counterpart for chemicalName, structureKey, molecularWeight, locationCount; rows still differ on the remaining 0 |

_The answer key itself runs in 0.3s — the floor any agent query is judged against._

### `rdkg_cross`

> For Fabry disease, take the phenotypes curated as features of the disease and keep those that also appear in an electronic-health-record co-occurrence association between Fabry disease itself and that phenotype — not an association between the phenotype and some other disease — whose supporting study reports both a total sample size and a log odds ratio. Return phenotype name, phenotype IRI, total sample size, and log odds ratio for the 10 with the largest total sample size, one row per supporting study result, breaking ties alphabetically by phenotype name and then by phenotype IRI.

Answered by `rdkg`, `oard-kg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 1/3 ⚠ | ✗ | 0.73 | 8.7 | `sparql_query` ×8.7, `get_schema` ×2, `describe_kg` ×1.7, `list_kgs` ×1, `submit_csv` ×1, `probe_namespaces` ×0.3 | 165s | 11s | 0/4 columns align; no counterpart for phenotypeName, phenotype, totalSampleSize, logOddsRatio; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG not named | 0/3 | ✗ | 0.40 | 3.7 | `sparql_query` ×3.7, `get_schema` ×1, `list_kgs` ×1, `probe_namespaces` ×1, `submit_csv` ×1, `describe_kg` ×0.7 | 83s | 16s | 0/4 columns align; no counterpart for phenotypeName, phenotype, totalSampleSize, logOddsRatio; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | 1/3 ⚠ | ✗ | 0.66 | 18 | `sparql_query` ×18, `submit_csv` ×1 | 216s | 84s | 0/4 columns align; no counterpart for phenotypeName, phenotype, totalSampleSize, logOddsRatio; rows still differ on the remaining 0 |

_The answer key itself runs in 0.5s — the floor any agent query is judged against._

### `spoke-genelab_cross`

> Two sources record which anatomical structures — organs and tissues, not cell types — their experiments examined: a spaceflight research repository, and a separate collection of expression assays that records the structure as a sample attribute. For the structures both sources record, return the 10 appearing in the most distinct assays of the separate collection. Count assays on both sides, and count them as follows. In the spaceflight repository, count every assay recorded against the structure, including the ground, vivarium and basal control assays it runs alongside the flown ones — do not restrict to assays flagged as flown. In the separate collection, count only its assays: that collection records the same sample attribute on its studies as well as on its assays, and the studies must not be counted. Return structure IRI, repository assay count, and separate-collection assay count, ordered by descending separate-collection assay count, then by structure IRI to break ties.

Answered by `spoke-genelab`, `gene-expression-atlas-okn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 6 | `sparql_query` ×6, `describe_kg` ×2, `get_schema` ×2, `submit_csv` ×1 | 69s | 4s |  |
| mcp-okn, all tools · KG not named | 3/3 | ✓ | 1.00 | 6 | `sparql_query` ×6, `get_schema` ×2, `describe_kg` ×1.3, `list_kgs` ×1, `submit_csv` ×1 | 106s | 24s |  |
| mcp-okn, all tools minus 20 tools · KG named | 2/3 ⚠ | ✗ | 0.73 | 21 | `sparql_query` ×21, `submit_csv` ×1.3 | 205s | 53s | 0/3 columns align; no counterpart for structure, spaceflightAssayCount, otherAssayCount; rows still differ on the remaining 0 |

_The answer key itself runs in 0.4s — the floor any agent query is judged against._

### `spoke-okn_cross`

> Take the genes recorded as associated with cardiomyopathy, and among the weighted gene-to-trait associations recorded for those same genes in a separate source, return the 10 with the highest weight — the numeric score attached to the gene-to-trait link. Return gene symbol, trait name, and weight, one row per gene-and-trait pair, ordered by descending weight, then alphabetically by gene symbol, then by trait name to break ties.

Answered by `spoke-okn`, `digcfdekg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 6.7 | `sparql_query` ×6.7, `get_schema` ×2, `list_kgs` ×1, `submit_csv` ×1 | 101s | 25s |  |
| mcp-okn, all tools · KG not named | 1/3 ⚠ | ✗ | 0.57 | 9 | `sparql_query` ×9, `get_schema` ×3, `describe_kg` ×1.3, `probe_namespaces` ×1.3, `list_kgs` ×1, `submit_csv` ×1 | 206s | 80s | 0/3 columns align; no counterpart for geneSymbol, traitName; values differ in weight; rows still differ on the remaining 0 |
| mcp-okn, all tools minus 20 tools · KG named | 1/3 ⚠ | ✗ | 0.40 | 23 | `sparql_query` ×23, `submit_csv` ×1.3 | 322s | 193s | 0/3 columns align; no counterpart for geneSymbol, traitName; values differ in weight; rows still differ on the remaining 0 |

_The answer key itself runs in 0.6s — the floor any agent query is judged against._

## Where the detail is

| Condition folder | Condition |
|---|---|
| `mcp-okn-all-tools__kg-named/` | mcp-okn, all tools · KG named |
| `mcp-okn-all-tools__kg-not-named/` | mcp-okn, all tools · KG not named |
| `mcp-okn-all-tools__kg-named__no-20-tools-a5907a/` | mcp-okn, all tools minus 20 tools · KG named |

Results are organized by **question**, not by condition:

```
<question>_results/
  ground_truth.csv          expected rows
  ground_truth.json         endpoint, engine, the answer key, its runtime
  summary.csv               this question across every condition
  <condition>/
    result.json             the scored comparison, all attempts
    attempt-1/
```

so `ground_truth.csv` can be diffed straight against any attempt's
`answer.csv`. Each attempt directory holds:

| File | Contents |
|---|---|
| `prompt.txt` | exactly what the agent was asked |
| `answer.csv` | what it submitted |
| `calls.json` | every tool call, timed — the metrics come from here |
| `agent.json` | the agent's own transcript |
| `command.txt` | the invocation, re-runnable **in place** (it embeds absolute log paths) |

_Generated by `okn-benchmark report --markdown`._
