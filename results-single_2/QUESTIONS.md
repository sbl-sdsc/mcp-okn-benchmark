# The twelve single-graph questions, across three models

This corpus is the **floor**. Each record asks one question of one knowledge graph: no cross-graph
join, no ontology expansion, no ablation. It exists so that harder studies can be read properly — a
model that cannot answer here has not failed at joins or hierarchies, it has failed at plain SPARQL
against a schema it was handed.

Run against a local checkout of mcp-okn over stdio. Sonnet and Haiku ran on build **`3ee9662`**;
the Opus arm ran two days later on **`c9e73ea`**, so the three columns are not build-identical — see
§1 of [`SUMMARY.md`](SUMMARY.md). Every figure here is derived from
`runs-*-single_2/conditions/*.json` and can be recomputed from `summary.csv` in the same
directories.

## The matrix

Attempts answered exactly, out of 3, one arm (`KG named`, full toolkit). *Exactly* here means right
rows **and** right order — `ordered_exact`, the criterion the figures count.

| Question (graph) | Opus 5 | Sonnet 5 | Haiku 4.5 | Total |
|---|:---:|:---:|:---:|---:|
| `gene-expression-atlas-okn` | 3 | 3 | 3 | **9/9** |
| `nde` | 3 | 3 | 3 | **9/9** |
| `oard-kg` | 3 | 3 | 3 | **9/9** |
| `spoke-okn` | 3 | 3 | 3 | **9/9** |
| `biomarkerkg` | 3 | 2 | 3 | 8/9 |
| `pankgraph` | 3 | 3 | 2 | 8/9 |
| `spoke-genelab` | 3 | 3 | 2 | 8/9 |
| `digcfdekg` | 3 | 3 | 1 | 7/9 |
| `ncipidkg` | 3 | 1 | 3 | 7/9 |
| `biobricks-aopwiki` | 3 | 3 | 0 | 6/9 |
| `prokn` | 3 | 1 | 1 | 5/9 |
| `rdkg` | 2 | 1 | 1 | 4/9 |

| | Opus 5 | Sonnet 5 | Haiku 4.5 |
|---|:---:|:---:|:---:|
| attempts exact and ordered | **35/36** | 29/36 | 25/36 |
| attempts exact, order ignored | **35/36** | 30/36 | 25/36 |
| records always exact and ordered | **11/12** | 8/12 | 6/12 |
| records always exact, order ignored | **11/12** | 9/12 | 6/12 |
| records ever exact | **12/12** | **12/12** | 11/12 |
| mean F1 | **0.9972** | 0.9407 | 0.7821 |

Ordering costs Sonnet one record and one attempt — it returns the right rows in the wrong order once
in thirty-six — and costs the other two models nothing.

**F1** is partial credit over the answer's rows as a multiset: `precision` = matching rows ÷ rows
returned, `recall` = matching rows ÷ rows in the key, `F1 = 2PR/(P+R)`. A row matches only if it
agrees cell for cell, with IRIs compared by local name where unambiguous and decimals at 6
significant digits. Where a table reports a *mean*, F1 is averaged across a question's attempts
first and then across questions. Full definition in [`SUMMARY.md`](SUMMARY.md).

## Reading the columns

**`rdkg` and `prokn` are the hardest columns**, 4/9 and 5/9. `prokn` is the sharper split: Opus
answers it 3/3 while Sonnet and Haiku manage 1 each, so it separates the strongest model from the
other two more cleanly than any other record. `rdkg` is hard for everyone, including Opus, whose two
misses on it are single attempts at F1 0.900 — one row of ten, not a wrong query.

**Four columns are 9/9**: `gene-expression-atlas-okn`, `nde`, `oard-kg` and `spoke-okn`. Every model
answers them on every attempt. They carry no discriminating information and exist to show the floor
is reachable.

**`biobricks-aopwiki` is Haiku's worst column**, 0/3 against 3/3 for the other two — the widest
single-record gap in the study, and one of the clearest illustrations that Haiku's failures here are
not about joins or hierarchies, because there are none.

**`biomarkerkg` and `rdkg` sit at Opus's boundary.** Opus scores 11/12 whichever way they fall:
`biomarkerkg` 3/3 with `rdkg` 2/3 in this pass, and the reverse on the earlier build (see
[`SUMMARY.md`](SUMMARY.md) §1). Neither record is settled, and a three-attempt sample cannot say
which will slip.

**`ncipidkg` is the record whose answer key was repaired** before any of this ran, after upstream
drift left the old prefix returning zero rows. It scores 7/9 — Opus and Haiku 3/3, Sonnet 1/3 — all
against the same repaired 87-row key. It is the one column where a reader should be most cautious,
because the key is newer than the corpus around it.

## What this corpus does not test

- **Graph selection.** `--kg-hint tags` names the graph. Choosing it is not part of what was scored.
- **Joins or hierarchies.** One graph per question, one query. `nde` touches `ubergraph`, but the
  prompt says to.
- **The toolkit.** One arm, no ablation. Eight of mcp-okn's 23 tools were called at all, and three
  account for nearly every call — this corpus gives most of the surface nothing to do.
- **Per-graph quality.** One record per graph. `rdkg` failing 5 of 9 is a fact about that record,
  not a verdict on that graph.
- **Significance.** Three attempts per cell. A 2→3 or 3→2 move is one episode, and several of the
  cells above are exactly that.
