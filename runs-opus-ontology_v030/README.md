# Benchmark results

## What was run

- **Corpus** — `benchmarks-ontology` (12 questions)
- **Model** — `claude-opus-5-5` (requested as `opus`)
- **Effort** — `high`
- **Attempts** — 3 per question
- **Agent** — Claude Code `2.1.302`
- **Answer keys** — QLever via `https://apps.okn.us/federation/sparql`
- **Execution** — strictly serial; timings are meaningless under contention

Each question gives the agent a prose description and asks it to return the
answer as CSV. That CSV is scored against a SPARQL query.

1 condition is compared:

| Condition | What the agent has | Graph named in the prompt |
|---|---|---|
| *mcp-okn, all tools · KG named* | the mcp-okn toolkit | yes |

There is no SPARQL-only floor here, deliberately. That arm has to be handed
the list of graph shortnames before it can form a legal query at all, and
given the list it recognizes the target rather than choosing it — so it
always names the graph and cannot sit on both sides of the KG axis. The
full toolkit is the reference instead.

## Did it get the right answer?

Each question was attempted several times. *Always* counts questions
that passed every attempt; *ever* counts those that passed at least
once. The gap between them is flakiness — and a flaky question is
usually telling you about the question, not about the server.

*Timed out* counts attempts killed at the agent timeout
having submitted nothing. Those are not wrong answers — they never reached
a verdict — but they still score as non-exact, so a condition with a
high count is reporting reliability as much as accuracy.

| Condition | Questions | Attempts each | Always | Ever | Success rate | Flaky | Timed out |
|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 12 | 3 | 8/12 (67%) | 11/12 (92%) | 83% | 3 | — |

## How hard did it have to work?

*Server time* is measured inside the server under test; *agent time* is the
rest of the wall clock, which is the model thinking.

| Condition | Queries | Failed queries | Distinct tools | Wall | Server | Agent |
|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 68.3 | 2.3 | 5 | 1075s | 502s | 574s |

## Which tools did it actually call?

A tool that is never called contributes nothing, whatever the scores say.

| Condition | Tools called | Withheld |
|---|---|---|
| mcp-okn, all tools · KG named | `sparql_query` ×68.3, `get_schema` ×18.3, `get_join_strategy` ×12.7, `submit_csv` ×12.0, `describe_kg` ×0.7 | — |

## Why the misses missed

| Condition | Question | Diagnosis |
|---|---|---|
| mcp-okn, all tools · KG named | `nde-expand_autoimmune` | 0/3 columns align; no counterpart for conditionName, condition, datasetCount; rows still differ on the remaining 0 |
| mcp-okn, all tools · KG named | `oard-kg-expand_metabolic` | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |
| mcp-okn, all tools · KG named | `pankgraph-expand_hormonesecretion` | 1/4 columns align; no counterpart for symbol, contrastCount, maxAbsLog2FC; rows match on the remaining 1 |
| mcp-okn, all tools · KG named | `rdkg-expand_neurological` | 1/5 columns align; no counterpart for geneSymbol, phenotypeCount, contrastCount, maxAbsLog2FC; rows match on the remaining 1 |

> Rows are compared whole, so an answer that finds the right rows and
> differs on a single field scores the same zero as a failed query.
> Read those as a question the prompt underdetermines, not as a
> capability gap.

## Question by question

Which question moved is invisible in the aggregates, and on a small
corpus it is most of the information.

### `nde-exact_autoimmune`

> I want to find autoimmune conditions where I could pair open research data with real-world clinical evidence. For autoimmune disease, give me the conditions that have both catalogued research datasets and electronic-health-record-derived associations to phenotypic features. Report the condition's name, its IRI and the number of distinct datasets. Use the disease term exactly as I have given it — do not expand it to subtypes, descendants or related terms. Give me the top 15 by dataset count, breaking ties by condition IRI.

Answered by `nde`, `oard-kg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 6 | `sparql_query` ×6, `get_join_strategy` ×1, `submit_csv` ×1, `get_schema` ×0.3 | 158s | 115s |  |

_The answer key itself runs in 2.4s — the floor any agent query is judged against._

### `nde-exact_cardiovascular`

> I want to find cardiovascular conditions where I could pair open research data with real-world clinical evidence. For cardiovascular disease, give me the conditions that have both catalogued research datasets and electronic-health-record-derived associations to phenotypic features. Report the condition's name, its IRI and the number of distinct datasets. Use the disease term exactly as I have given it — do not expand it to subtypes, descendants or related terms. Give me the top 15 by dataset count, breaking ties by condition IRI.

Answered by `nde`, `oard-kg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 7 | `sparql_query` ×7, `get_join_strategy` ×1, `submit_csv` ×1, `get_schema` ×0.3 | 189s | 148s |  |

_The answer key itself runs in 0.3s — the floor any agent query is judged against._

### `nde-expand_autoimmune`

> I want to find autoimmune conditions where I could pair open research data with real-world clinical evidence. For autoimmune disease, give me the conditions that have both catalogued research datasets and electronic-health-record-derived associations to phenotypic features. Report the condition's name, its IRI and the number of distinct datasets. Give me the top 15 by dataset count, breaking ties by condition IRI.

Answered by `nde`, `oard-kg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 2/3 ⚠ | ✗ | 0.78 | 2.3 | `sparql_query` ×2.3, `get_join_strategy` ×1, `get_schema` ×1, `submit_csv` ×1 | 50s | 6s | 0/3 columns align; no counterpart for conditionName, condition, datasetCount; rows still differ on the remaining 0 |

_The answer key itself runs in 11.0s — the floor any agent query is judged against._

### `nde-expand_cardiovascular`

> I want to find cardiovascular conditions where I could pair open research data with real-world clinical evidence. For cardiovascular disease, give me the conditions that have both catalogued research datasets and electronic-health-record-derived associations to phenotypic features. Report the condition's name, its IRI and the number of distinct datasets. Give me the top 15 by dataset count, breaking ties by condition IRI.

Answered by `nde`, `oard-kg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 2 | `sparql_query` ×2, `get_join_strategy` ×1, `get_schema` ×1, `submit_csv` ×1 | 38s | 4s |  |

_The answer key itself runs in 1.4s — the floor any agent query is judged against._

### `oard-kg-exact_metabolic`

> I want to compare what shows up in clinical records against what the literature has curated. For inborn errors of metabolism, give me the diseases that have both electronic-health-record-derived phenotype associations and curated phenotype descriptions. Report the disease's name, its IRI, the number of distinct phenotypic features seen in the health records and the number of distinct curated features. Use the disease term exactly as I have given it — do not expand it to subtypes, descendants or related terms. Give me the top 15 by the health-record count, breaking ties by the disease's IRI.

Answered by `oard-kg`, `rdkg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 7 | `sparql_query` ×7, `get_schema` ×2, `get_join_strategy` ×1, `submit_csv` ×1 | 132s | 91s |  |

_The answer key itself runs in 1.0s — the floor any agent query is judged against._

### `oard-kg-expand_metabolic`

> I want to compare what shows up in clinical records against what the literature has curated. For inborn errors of metabolism, give me the diseases that have both electronic-health-record-derived phenotype associations and curated phenotype descriptions. Report the disease's name, its IRI, the number of distinct phenotypic features seen in the health records and the number of distinct curated features. Give me the top 15 by the health-record count, breaking ties by the disease's IRI.

Answered by `oard-kg`, `rdkg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 0/3 | ✗ | 0.93 | 4.3 | `sparql_query` ×4.3, `get_schema` ×2, `get_join_strategy` ×1, `submit_csv` ×1 | 57s | 10s | 3/4 columns align; no counterpart for curatedPhenotypeCount; rows match on the remaining 3 |

_The answer key itself runs in 1.2s — the floor any agent query is judged against._

### `pankgraph-exact_hormonesecretion`

> I work on pancreatic islet biology. I'm interested in hormone secretion as a biological process. Use that process term exactly as I have given it — do not expand it to sub-processes, descendants or related terms. Which islet genes annotated to it turn up as strongly differentially expressed in published human expression experiments — say an absolute log2 fold change of at least 6 together with an adjusted p-value below 1e-20? Give me the gene symbol, the IRI of the process term I asked about, how many such contrasts it appears in, and its largest absolute log2 fold change. Top 15 by contrast count, breaking ties by gene symbol.

Answered by `pankgraph`, `gene-expression-atlas-okn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 4 | `sparql_query` ×4, `get_schema` ×2, `get_join_strategy` ×1, `submit_csv` ×1 | 46s | 13s |  |

_The answer key itself runs in 9.5s — the floor any agent query is judged against._

### `pankgraph-expand_hormonesecretion`

> I work on pancreatic islet biology. I'm interested in hormone secretion as a biological process. Which islet genes annotated to it turn up as strongly differentially expressed in published human expression experiments — say an absolute log2 fold change of at least 6 together with an adjusted p-value below 1e-20? Give me the gene symbol, the IRI of the process term I asked about, how many such contrasts it appears in, and its largest absolute log2 fold change. Top 15 by contrast count, breaking ties by gene symbol.

Answered by `pankgraph`, `gene-expression-atlas-okn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 2/3 ⚠ | ✗ | 0.71 | 3.7 | `sparql_query` ×3.7, `get_schema` ×2, `get_join_strategy` ×1, `submit_csv` ×1 | 47s | 5s | 1/4 columns align; no counterpart for symbol, contrastCount, maxAbsLog2FC; rows match on the remaining 1 |

_The answer key itself runs in 0.9s — the floor any agent query is judged against._

### `rdkg-exact_musculoskeletal`

> I am looking at musculoskeletal disease and want the cases where the clinical picture is well described and there is something measurable to test for. For musculoskeletal disorders, give me the diseases that have both recorded phenotypic features and at least one curated biomarker. Report the disease's name, its IRI and the number of distinct phenotypic features recorded for it. Use the disease term exactly as I have given it — do not expand it to subtypes, descendants or related terms. Give me the top 15 by phenotype count, breaking ties by the disease's IRI.

Answered by `rdkg`, `biomarkerkg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 4 | `sparql_query` ×4, `get_schema` ×1.7, `get_join_strategy` ×1, `submit_csv` ×1 | 41s | 3s |  |

_The answer key itself runs in 2.4s — the floor any agent query is judged against._

### `rdkg-exact_neurological`

> I work on rare disease genetics. I'm interested in rare diseases with neurological involvement. Use that phenotype term exactly as I have given it — do not expand it to subtypes, descendants or related terms. Which causal genes — meaning a specific variant is on record as causing the disease, not genes merely reported as associated with it or as contributing risk factors — turn up as strongly differentially expressed in published human expression experiments, say an absolute log2 fold change of at least 2 together with an adjusted p-value below 1e-10? For each gene report five things: its symbol; the number of distinct neurological features recorded across the diseases it causes; the number of those diseases; the number of expression contrasts it appears in; and its largest absolute log2 fold change. Top 15 by contrast count, breaking ties by gene symbol.

Answered by `rdkg`, `gene-expression-atlas-okn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 14 | `sparql_query` ×14, `get_schema` ×2, `get_join_strategy` ×1, `submit_csv` ×1 | 163s | 72s |  |

_The answer key itself runs in 6.7s — the floor any agent query is judged against._

### `rdkg-expand_musculoskeletal`

> I am looking at musculoskeletal disease and want the cases where the clinical picture is well described and there is something measurable to test for. For musculoskeletal disorders, give me the diseases that have both recorded phenotypic features and at least one curated biomarker. Report the disease's name, its IRI and the number of distinct phenotypic features recorded for it. Give me the top 15 by phenotype count, breaking ties by the disease's IRI.

Answered by `rdkg`, `biomarkerkg`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 3/3 | ✓ | 1.00 | 2.3 | `sparql_query` ×2.3, `get_schema` ×2, `get_join_strategy` ×1, `submit_csv` ×1 | 42s | 6s |  |

_The answer key itself runs in 1.1s — the floor any agent query is judged against._

### `rdkg-expand_neurological`

> I work on rare disease genetics. I'm interested in rare diseases with neurological involvement. Which causal genes — meaning a specific variant is on record as causing the disease, not genes merely reported as associated with it or as contributing risk factors — turn up as strongly differentially expressed in published human expression experiments, say an absolute log2 fold change of at least 2 together with an adjusted p-value below 1e-10? For each gene report five things: its symbol; the number of distinct neurological features recorded across the diseases it causes; the number of those diseases; the number of expression contrasts it appears in; and its largest absolute log2 fold change. Top 15 by contrast count, breaking ties by gene symbol.

Answered by `rdkg`, `gene-expression-atlas-okn`.

Every column is a **per-attempt average**: *Exact* counts attempts that matched, and *Order*, *F1*, *Queries*, *Tools*, *Wall* and *Server* are means over the same attempts. *Order* ticks only if every attempt matched.

| Condition | Exact | Order | F1 | Queries | Tools called | Wall | Server | Notes |
|---|---|---|---|---|---|---|---|---|
| mcp-okn, all tools · KG named | 2/3 ⚠ | ✗ | 0.93 | 11.7 | `sparql_query` ×11.7, `get_schema` ×2, `get_join_strategy` ×1.7, `submit_csv` ×1, `describe_kg` ×0.7 | 115s | 28s | 1/5 columns align; no counterpart for geneSymbol, phenotypeCount, contrastCount, maxAbsLog2FC; rows match on the remaining 1 |

_The answer key itself runs in 1.7s — the floor any agent query is judged against._

## Where the detail is

| Condition folder | Condition |
|---|---|
| `mcp-okn-all-tools__kg-named/` | mcp-okn, all tools · KG named |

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
