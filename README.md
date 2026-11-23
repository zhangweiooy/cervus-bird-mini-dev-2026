# Cervus on BIRD Mini-Dev 2026 SQLite

**Cervus with `deepseek-flash` achieved 73.2% SQLite execution accuracy (366/500)** on the 2026 BIRD Mini-Dev update. This is the result of one completed run covering all 500 questions across 11 databases. [BIRD Mini-Dev dataset](https://huggingface.co/datasets/birdsql/bird_mini_dev)

| Evaluation detail | Setting |
| --- | --- |
| Dataset | `birdsql/bird_mini_dev`, revision `5b256b5a9c17478f06ed6912612e9a14d17065c8` |
| Split and dialect | `mini_dev_sqlite`, SQLite 3.49.1 |
| Model | `deepseek-flash`, as identified by the inference gateway |
| Benchmark evidence | The official per-question `evidence` field was included verbatim |
| Predictions | 475 delivered SQL statements and 25 questions without a delivery |
| Runtime limits | 12 concurrent questions, a 720 s generation deadline and a 900 s worker deadline |

## Method

Cervus received each benchmark question and its official evidence. It retrieved relevant information from the database-specific semantic source, generated a structured relational plan, checked its references and bindings, and compiled the plan into a SQLite statement with typed parameters. The run used the native Cervus query service and its published, database-specific semantic sources. Earlier development on the public Mini-Dev benchmark informed some source and runtime refinements.

The retry policy allowed a fresh generation attempt after an eligible failure with a verified terminal receipt. Each attempt shared a budget of up to 20 model calls across its stages. The run selected the first SQL statement delivered by Cervus. After the selection and attempt ledger were sealed, the evaluator used the reference SQL to calculate EX. Twenty questions received a retry, with 47 extra attempts in total. Eleven of those questions went from no SQL delivery to a delivery. The ledger counted 1,577 model calls across all 547 attempts. Two earlier batches ended with infrastructure faults before a complete scoring selection. This report uses the first fully closed 500-question run.

## Results by database

| Database | Questions | SQL delivered | EX matches |
| --- | ---: | ---: | ---: |
| california_schools | 49 | 48 | 40 |
| card_games | 69 | 69 | 48 |
| codebase_community | 31 | 30 | 20 |
| debit_card_specializing | 14 | 14 | 11 |
| european_football_2 | 31 | 27 | 21 |
| financial | 46 | 46 | 36 |
| formula_1 | 55 | 53 | 49 |
| student_club | 37 | 33 | 25 |
| superhero | 50 | 50 | 35 |
| thrombosis_prediction | 86 | 76 | 54 |
| toxicology | 32 | 29 | 27 |
| **Total** | **500** | **475** | **366** |

## Scoring and reproduction

The prediction file contains one record per question ID in ascending order. Each record includes `question_id`, `db_id` and the SQL evaluated, with `sql: null` for the 25 undelivered queries. The scoring manifest pins the dataset, SQLite fixtures, scorer files, runtime build and prediction file. The database seed digests match the 2026 Harbor SQLite release. The toxicology seed corresponds to the Harbor image; the toxicology file distributed in the earlier Mini-Dev ZIP archive has a different digest. [Final predictions](sqlite-predictions.jsonl) · [Scoring manifest](scoring-manifest.json)

To reproduce the score, pair each prediction with the pinned reference using both identifiers. For each non-null prediction, execute the prediction and reference against the matching read-only SQLite database and apply the official BIRD EX result-set comparison. Count undelivered predictions and SQL execution failures as zero and divide by all 500 questions. One delivered prediction failed execution. [BIRD SQLite evaluator](https://github.com/bird-bench/mini_dev/tree/1c49a375e76c471e218564da3f4617513d33e371/evaluation)

Our evaluation used the pinned official EX comparison with a read-only SQLite connector. Before scoring, the harness checked that substituting typed parameters with SQLite literals preserved execution. Every exported SQL string was checked against the hash of the exact string used for scoring.
