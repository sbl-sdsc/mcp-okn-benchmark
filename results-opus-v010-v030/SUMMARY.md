# What changed between mcp-okn v0.1.0 and v0.3.0

Opus answering all three corpora — single-graph, cross-graph in three tool conditions, and ontology
— through **mcp-okn v0.1.0** and **v0.3.0**, three attempts per record: **540 episodes** in three
runs of 180.

The three studies in [`results-single_2/`](../results-single_2/SUMMARY.md),
[`results-cross_2/`](../results-cross_2/SUMMARY.md) and
[`results-ontology_2/`](../results-ontology_2/SUMMARY.md) hold the server fixed and compare models.
This one holds the model family fixed and compares server builds. Its first column is the Opus arm of
those three studies, reused unchanged.

**The headline: with the model held fixed, v0.3.0 answers as well as v0.1.0 everywhere except the
ontology corpus, with 17% fewer queries — and about 40% fewer wherever the full toolkit meets a
named graph. It costs 24% more per attempt, because its `get_schema` replies are more than twice as
long.** The ontology corpus is the exception: 34 exact attempts of 36 on v0.1.0, 30 on v0.3.0. Every
one of those misses walked the hierarchy correctly and then counted something differently.

![overview.svg](overview.svg)

## 1. The three runs

`--model opus` is an alias, and it moved between the two sweeps: it resolved to `claude-opus-5` in
September and to `claude-opus-5-5` by October. Running v0.3.0 only under the alias would have
changed the server and the model at once, so v0.3.0 was run twice — once under the alias, once with
`--model claude-opus-5` pinned. That middle run is what makes the comparison readable.

| Run | Runs roots | mcp-okn | Model | Claude Code | When |
|---|---|---|---|---|---|
| **v0.1.0 · Opus 5** | `runs-opus-{single,cross,ontology}_2/` | 0.1.0 — `c9e73ea`; cross on `3ee9662` + `6d10cc2` | `claude-opus-5` | 2.1.260–261 | 2026-09 |
| **v0.3.0 · Opus 5** | `runs-opus5-{single,cross,ontology}_v030/` | 0.3.0 — `78b7317` | `claude-opus-5` | 2.1.302 | 2026-10-17 |
| **v0.3.0 · Opus 5.5** | `runs-opus-{single,cross,ontology}_v030/` | 0.3.0 — `78b7317` | `claude-opus-5-5` | 2.1.302 | 2026-10-17 |

Read the rows in pairs:

- **Rows 1 → 2 is the server comparison.** Same model, same effort, same prompts but three; only
  the build changed (and the Claude Code CLI, and the endpoint's behaviour — see §6).
- **Rows 2 → 3 is the model comparison.** Same build, same day, same CLI; only the model changed.
- Rows 1 → 3 is what the alias alone would have shown, and it mixes the two.

Everything else is the `_2` setup unchanged: effort `high`, three attempts per record, the full
23-tool surface over stdio from a local checkout, and the same three cross-graph arms — the graph
named, the graph not named, and twenty of the twenty-three tools withheld at the proxy.

**What v0.3.0 changed, for these corpora.** Fifty-four commits separate the builds. The one an agent
meets on every attempt is that `get_schema` now reads per-graph schema files built from each graph's
VoID description rather than the hand-curated ones, with a column saying how each predicate is
stored and per-pattern query guidance. The rest — crosswalks, worked transcripts, diagram fixes, new
graphs — sits behind tools these corpora rarely call.

## 2. Accuracy

| Study / arm | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|
| single | 35/36 | 36/36 | 36/36 |
| cross, KG named | 36/36 | 36/36 | 36/36 |
| cross, KG not named | 35/36 | 35/36 | 36/36 |
| cross, 20 tools withheld | 35/36 | 34/36 | 32/36 |
| ontology | 34/36 | 30/36 | 33/36 |
| **all five** | **175/180** | **171/180** | **173/180** |

**On the single-graph and cross-graph corpora the build changes nothing.** With Opus 5 on both,
those four arms go from 141 to 141 exact attempts: one miss fixed in single, one moved within the
not-named arm, one added in the withheld arm. None of those is more than one attempt on one record.

**The withheld arm is the control the design provides.** It removes twenty of the server's tools,
so whatever v0.3.0 did to them cannot matter there — and with the model fixed it doesn't: 35 against
34 exact, **444 queries against 444**. The 32/36 in the third row is the model's. All four of its
misses are records Opus 5 got 3/3 on the same build (`biomarkerkg`, `ncipidkg` twice, `pankgraph`),
and the one record Opus 5 misses on both builds, `prokn`, Opus 5.5 gets 3/3.

![outcome-cross.svg](outcome-cross.svg)

**The ontology drop is real in the sense that it happened, and small in the sense that it is three
records.** Five attempts fewer on `nde-expand_autoimmune` (3/3 → 1/3),
`rdkg-expand_neurological` (3/3 → 1/3) and `pankgraph-expand_hormonesecretion` (3/3 → 2/3), less
one gained on `oard-kg-expand_metabolic` (2/3 → 3/3): four in all. §5 reads each one.

![outcome-ontology.svg](outcome-ontology.svg)

## 3. Queries

| Study / arm | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|
| single | 5.6 | 3.3 | 2.7 |
| cross, KG named | 5.6 | 3.5 | 3.0 |
| cross, KG not named | 5.1 | 4.3 | 3.2 |
| cross, 20 tools withheld | 12.3 | 12.3 | 9.3 |
| ontology | 9.4 | 8.4 | 5.7 |
| **all five** | **7.6** | **6.4** | **4.8** |

Queries per attempt. Totals are 1,372, 1,145 and 860.

**The build's saving is where its schema is read.** The two arms where the graph is named and every
tool is available drop by 41% and 38% with the model fixed: single 201 → 119 queries, cross 202 →
125. Where the graph is not named it falls to 17% (185 → 154), and where the tools are withheld it is
zero. The model's saving, by contrast, is everywhere — another 14–32% in every arm, including 24% in
the withheld arm, where the build cannot help.

The mechanism is not more tool calls. `get_schema` is called about as often on both builds — once
per attempt in single, about twice in cross — and the other helper tools barely move. What changes
is what comes back: an agent that has read a v0.3.0 schema runs fewer exploratory queries before
writing the one it submits. `prokn_single` is the clearest case, at 37 queries over three attempts
on v0.1.0 and 15 on v0.3.0.

| Tool calls per attempt, single | `sparql_query` | `get_schema` | `describe_kg` | `probe_namespaces` |
|---|---:|---:|---:|---:|
| v0.1.0 · Opus 5 | 5.58 | 1.00 | 0.22 | 0.36 |
| v0.3.0 · Opus 5 | 3.31 | 1.00 | 0.39 | 0.17 |
| v0.3.0 · Opus 5.5 | 2.67 | 0.92 | 0.00 | 0.08 |

The ontology corpus saves least from the build (9.4 → 8.4), and is the only one where Opus 5 called
*more* helper tools on v0.3.0: `probe_namespaces` 0.83 → 1.25 per attempt and
`expand_ontology_term` 0.06 → 0.22.

![queries-single.svg](queries-single.svg)

## 4. Cost and time

| All five arms | mean F1 | queries | cost | cost per attempt | median wall |
|---|---:|---:|---:|---:|---:|
| v0.1.0 · Opus 5 | 0.982 | 1,372 | $87.58 | $0.49 | 63s |
| v0.3.0 · Opus 5 | 0.966 | 1,145 | $108.83 | $0.60 | 58s |
| v0.3.0 · Opus 5.5 | 0.975 | 860 | $61.97 | $0.34 | 47s |

**Fewer queries did not make v0.3.0 cheaper; it made it 24% dearer.** The cause is the schema reply.
The median `get_schema` reply is 11,680 characters on v0.1.0 and 27,928 on v0.3.0 in the
single-graph corpus, and 12,098 against 27,908 in the cross-graph one. It enters the context once and
is re-read on every later turn, so the input an attempt carries rises from 228K tokens to 263K, and
the newly cached part from 27K to 37K, while turns per attempt fall only from 14 to 13. The ontology
corpus's graphs got a much smaller increase (10,264 → 12,533), and its cost barely moved ($22.53 →
$23.82).

| Per arm: cost | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|
| single | $10.68 | $13.22 | $9.04 |
| cross, KG named | $16.16 | $19.72 | $13.06 |
| cross, KG not named | $18.71 | $29.95 | $17.21 |
| cross, 20 tools withheld | $19.49 | $22.11 | $11.29 |
| ontology | $22.53 | $23.82 | $11.37 |

Opus 5.5 is the cheapest of the three in every arm, by 32–52% against Opus 5 on the same build: it
takes fewer turns (10 per attempt) and writes fewer output tokens.

![cost-cross.svg](cost-cross.svg)

**Server time is not comparable across the two sweeps**, so no claim here rests on it. The figures
are drawn ([`server-time-single.svg`](server-time-single.svg),
[`server-time-cross.svg`](server-time-cross.svg),
[`server-time-ontology.svg`](server-time-ontology.svg)) but the endpoint behaved differently in
October — §6.

## 5. The ontology misses, one by one

Every miss is in the counting, not the expansion. Every `-expand` attempt in all three runs walked the
hierarchy. 18 of 18 on v0.3.0 with Opus 5 wrote `subClassOf*`, as did 16 on v0.1.0 and 15 with
Opus 5.5; the other five used a single `rdfs:subClassOf` hop against ubergraph, which stores the
closure. The
rows below are what each wrong answer got wrong.

| Record | Run | What differed from the answer key |
|---|---|---|
| `nde-expand_autoimmune` #1, #3 | v0.3.0 · Opus 5 | one row of fifteen: autoimmune polyendocrinopathy counted at 17 datasets instead of 14, after an added `skos:exactMatch` hop matched datasets the key does not |
| `nde-expand_autoimmune` #2 | v0.3.0 · Opus 5.5 | the oard-kg existence test left out, so conditions with no EHR evidence — and the root term itself — are counted |
| `rdkg-expand_neurological` #1, #2 | v0.3.0 · Opus 5 | the phenotype and disease counts right; the contrast count filtered differently (35 and 40 against 68 for TRANK1), which reorders the top 15 |
| `rdkg-expand_neurological` #1 | v0.3.0 · Opus 5.5 | the same column, off by one (69 against 68 for TRANK1), which swaps two rows |
| `pankgraph-expand_hormonesecretion` #1 | v0.3.0 · Opus 5, Opus 5.5 | contrast counts low on every row (IL6 at 10 and 11 against 15), which reorders them |
| `rdkg-exact_neurological` | v0.1.0 #3, v0.3.0 · Opus 5 #1 | rows where the key is empty: the `-exact` twin asks for the un-expanded answer, and the attempt expanded anyway |
| `oard-kg-expand_metabolic` #3 | v0.1.0 · Opus 5 | `curatedPhenotypeCount` one high for Fabry disease (94 against 93): every rdkg `has_phenotype` object counted, one of them a disease rather than a phenotypic feature |

`oard-kg-expand_metabolic` moves one attempt the other way. What is left of the drop is two records where v0.1.0's Opus 5 was 3/3 and v0.3.0's
Opus 5 was 1/3, and one where it was 3/3 against 2/3 — each a counting choice on a correctly
expanded set, and each something three attempts cannot distinguish from noise. It is worth a
rerun at more attempts before it is worth an explanation.

![f1-ontology.svg](f1-ontology.svg)

## 6. Caveats

- **Three prompts are not like for like.** `biomarkerkg_single`, `biobricks-aopwiki_cross` and
  `pankgraph_cross` were reworded on 2026-10-16, after the v0.1.0 runs. The other 33 prompts are
  byte-identical across all three runs. None of the reworded three changed the accuracy picture:
  `biomarkerkg_single` and `pankgraph_cross` are 3/3 in every run on the full toolkit, and
  `biobricks-aopwiki_cross` has one miss, on v0.3.0 · Opus 5 in the not-named arm.
- **The endpoint behaved differently in October.** In September a query that ran too long got
  QLever's HTTP 429 "Operation timed out" after about 30 seconds, which mcp-okn reports back as a
  soft error. In October 17 queries (Opus 5) and 20 (Opus 5.5) ran past the harness's 120-second
  client timeout instead; none did in September. mcp-okn's SPARQL timeout and retry code is the same
  in both builds, so this is the endpoint, not the server. It is why server time is not compared.
- **Claude Code moved from 2.1.260–261 to 2.1.302** between the sweeps, alongside the build.
- **The v0.1.0 cross-graph runs were on a different 0.1.0 commit** from the single and ontology
  ones: `3ee9662` plus the ncipidkg guidance rewrite (`6d10cc2`) against `c9e73ea`. All three report
  version 0.1.0; `results-single_2/` measured the difference as invisible in that corpus.
- **The v0.3.0 ontology runs did not pass `--controls`.** That flag only names the strategy behind
  a wrong answer and never changes a score, so the numbers are comparable; the v0.3.0 misses simply
  have no named strategy attached.
- **One answer key was corrected after these runs, and all three are re-scored against it.**
  `oard-kg-expand_metabolic` counted every rdkg `has_phenotype` object, so Fabry disease scored 94
  features, one of them a disease. The key now counts only `biolink:PhenotypicFeature` objects, as
  the question asks, giving 93. The episodes are unchanged; `okn-benchmark rescore` re-judged the
  stored answers. Under the old key this record failed 8 of 9 attempts here; under the new one, 1.
- **n is small.** Twelve records, three attempts. A difference of one or two attempts in an arm is
  one or two episodes; the ontology difference is four, on four records.

## 7. Per record

Exact attempts, then queries per attempt as attempt 1·2·3 = total.

### Single graph

| Record | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 | queries v0.1.0 | queries v0.3.0 · Opus 5 | queries v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 6·7·7 = 20 | 3·2·3 = 8 | 2·3·5 = 10 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 8·8·6 = 22 | 3·2·3 = 8 | 2·2·2 = 6 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 3·3·3 = 9 | 2·3·3 = 8 | 3·2·2 = 7 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 3·5·6 = 14 | 4·4·3 = 11 | 3·3·2 = 8 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 6·6·6 = 18 | 3·4·3 = 10 | 4·2·4 = 10 |
| `nde` | 3/3 | 3/3 | 3/3 | 8·3·4 = 15 | 6·2·4 = 12 | 1·1·2 = 4 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 3·2·8 = 13 | 2·2·3 = 7 | 2·2·2 = 6 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 6·6·6 = 18 | 4·5·4 = 13 | 4·4·3 = 11 |
| `prokn` | 3/3 | 3/3 | 3/3 | 12·14·11 = 37 | 7·3·5 = 15 | 4·2·3 = 9 |
| `rdkg` | 2/3 | 3/3 | 3/3 | 10·6·4 = 20 | 3·4·2 = 9 | 3·3·3 = 9 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 2·2·2 = 6 | 2·2·2 = 6 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3·3·3 = 9 | 3·5·4 = 12 | 4·3·3 = 10 |

### Cross graph, KG named

| Record | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 | queries v0.1.0 | queries v0.3.0 · Opus 5 | queries v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 5·6·4 = 15 | 5·5·4 = 14 | 3·4·2 = 9 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 6·9·7 = 22 | 3·4·5 = 12 | 6·3·4 = 13 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 17·7·10 = 34 | 5·8·6 = 19 | 6·3·2 = 11 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 7·10·9 = 26 | 3·4·3 = 10 | 7·4·9 = 20 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 7·6·8 = 21 | 2·2·2 = 6 | 2·2·5 = 9 |
| `nde` | 3/3 | 3/3 | 3/3 | 1·1·1 = 3 | 1·2·1 = 4 | 3·3·2 = 8 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 7·3·7 = 17 | 6·1·3 = 10 | 1·2·1 = 4 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 7·4·5 = 16 | 5·4·3 = 12 | 4·3·3 = 10 |
| `prokn` | 3/3 | 3/3 | 3/3 | 4·5·4 = 13 | 5·2·1 = 8 | 1·1·1 = 3 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 7·5·5 = 17 | 5·4·3 = 12 | 3·5·4 = 12 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 3·2·3 = 8 | 2·4·2 = 8 | 1·1·1 = 3 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 3·4·3 = 10 | 4·3·3 = 10 | 3·2·2 = 7 |

### Cross graph, KG not named

| Record | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 | queries v0.1.0 | queries v0.3.0 · Opus 5 | queries v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 2/3 | 3/3 | 3·5·5 = 13 | 3·3·2 = 8 | 2·3·2 = 7 |
| `biomarkerkg` | 3/3 | 3/3 | 3/3 | 6·7·8 = 21 | 7·8·7 = 22 | 3·4·4 = 11 |
| `digcfdekg` | 2/3 | 3/3 | 3/3 | 8·3·6 = 17 | 6·7·7 = 20 | 5·10·2 = 17 |
| `gene-expression-atlas-okn` | 3/3 | 3/3 | 3/3 | 9·8·8 = 25 | 4·4·3 = 11 | 7·7·7 = 21 |
| `ncipidkg` | 3/3 | 3/3 | 3/3 | 5·6·5 = 16 | 2·2·3 = 7 | 4·4·4 = 12 |
| `nde` | 3/3 | 3/3 | 3/3 | 2·1·1 = 4 | 2·1·1 = 4 | 2·2·2 = 6 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 4·3·2 = 9 | 5·2·5 = 12 | 1·3·1 = 5 |
| `pankgraph` | 3/3 | 3/3 | 3/3 | 4·9·3 = 16 | 5·4·3 = 12 | 2·3·2 = 7 |
| `prokn` | 3/3 | 3/3 | 3/3 | 12·12·7 = 31 | 9·9·9 = 27 | 2·1·1 = 4 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 4·4·4 = 12 | 5·6·7 = 18 | 3·8·4 = 15 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 2·2·3 = 7 | 1·1·1 = 3 | 1·1·1 = 3 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 4·6·4 = 14 | 3·3·4 = 10 | 2·3·2 = 7 |

### Cross graph, 20 tools withheld

| Record | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 | queries v0.1.0 | queries v0.3.0 · Opus 5 | queries v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|---:|---:|---:|
| `biobricks-aopwiki` | 3/3 | 3/3 | 3/3 | 12·8·8 = 28 | 9·9·9 = 27 | 11·5·8 = 24 |
| `biomarkerkg` | 3/3 | 3/3 | 2/3 | 31·26·26 = 83 | 19·18·20 = 57 | 15·12·16 = 43 |
| `digcfdekg` | 3/3 | 3/3 | 3/3 | 11·15·11 = 37 | 14·14·13 = 41 | 15·13·9 = 37 |
| `gene-expression-atlas-okn` | 3/3 | 2/3 | 3/3 | 27·12·10 = 49 | 12·16·8 = 36 | 9·7·9 = 25 |
| `ncipidkg` | 3/3 | 3/3 | 1/3 | 12·11·9 = 32 | 15·15·17 = 47 | 10·15·9 = 34 |
| `nde` | 3/3 | 3/3 | 3/3 | 11·9·11 = 31 | 7·8·6 = 21 | 4·4·5 = 13 |
| `oard-kg` | 3/3 | 3/3 | 3/3 | 15·16·11 = 42 | 14·11·10 = 35 | 8·9·7 = 24 |
| `pankgraph` | 3/3 | 3/3 | 2/3 | 9·5·8 = 22 | 11·14·17 = 42 | 10·15·18 = 43 |
| `prokn` | 2/3 | 2/3 | 3/3 | 15·12·13 = 40 | 13·24·15 = 52 | 8·9·10 = 27 |
| `rdkg` | 3/3 | 3/3 | 3/3 | 8·8·11 = 27 | 8·9·14 = 31 | 10·7·9 = 26 |
| `spoke-genelab` | 3/3 | 3/3 | 3/3 | 13·8·9 = 30 | 9·11·12 = 32 | 6·11·6 = 23 |
| `spoke-okn` | 3/3 | 3/3 | 3/3 | 6·11·6 = 23 | 8·7·8 = 23 | 5·5·6 = 16 |

### Ontology

| Record | v0.1.0 · Opus 5 | v0.3.0 · Opus 5 | v0.3.0 · Opus 5.5 | queries v0.1.0 | queries v0.3.0 · Opus 5 | queries v0.3.0 · Opus 5.5 |
|---|---:|---:|---:|---:|---:|---:|
| `nde-expand_autoimmune` | 3/3 | 1/3 | 2/3 | 1·1·1 = 3 | 4·3·12 = 19 | 2·2·3 = 7 |
| `nde-exact_autoimmune` | 3/3 | 3/3 | 3/3 | 5·7·6 = 18 | 6·7·7 = 20 | 7·3·8 = 18 |
| `nde-expand_cardiovascular` | 3/3 | 3/3 | 3/3 | 2·2·2 = 6 | 5·1·2 = 8 | 2·2·2 = 6 |
| `nde-exact_cardiovascular` | 3/3 | 3/3 | 3/3 | 7·8·7 = 22 | 8·8·10 = 26 | 8·7·6 = 21 |
| `pankgraph-expand_hormonesecretion` | 3/3 | 2/3 | 2/3 | 8·7·7 = 22 | 3·4·3 = 10 | 3·4·4 = 11 |
| `pankgraph-exact_hormonesecretion` | 3/3 | 3/3 | 3/3 | 6·10·14 = 30 | 9·6·8 = 23 | 3·4·5 = 12 |
| `oard-kg-expand_metabolic` | 2/3 | 3/3 | 3/3 | 5·6·5 = 16 | 2·5·3 = 10 | 4·4·5 = 13 |
| `oard-kg-exact_metabolic` | 3/3 | 3/3 | 3/3 | 8·9·9 = 26 | 7·9·5 = 21 | 6·7·8 = 21 |
| `rdkg-expand_musculoskeletal` | 3/3 | 3/3 | 3/3 | 11·11·6 = 28 | 9·7·8 = 24 | 2·2·3 = 7 |
| `rdkg-exact_musculoskeletal` | 3/3 | 3/3 | 3/3 | 12·7·5 = 24 | 7·10·9 = 26 | 3·5·4 = 12 |
| `rdkg-expand_neurological` | 3/3 | 1/3 | 2/3 | 11·17·11 = 39 | 8·17·18 = 43 | 17·11·7 = 35 |
| `rdkg-exact_neurological` | 2/3 | 2/3 | 3/3 | 32·34·40 = 106 | 22·25·26 = 73 | 12·16·14 = 42 |

## Rebuilding

```
uv run python results-opus-v010-v030/build_stats.py        # every table above, from the runs
uv run python results-opus-v010-v030/build_comparison.py   # the sixteen SVGs
./results-opus-v010-v030/build_png.sh                      # 2x PNG copies
uv run python results-opus-v010-v030/build_html.py         # SUMMARY.html
```
