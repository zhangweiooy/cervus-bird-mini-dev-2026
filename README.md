# Cervus + DeepSeek-V4.1-Flash on BIRD Mini-Dev 2026

Cervus scored **1,107/1,500 (73.80% strict EX)** across the three dialects of [BIRD Mini-Dev 2026](https://huggingface.co/datasets/birdsql/bird_mini_dev/tree/5b256b5a9c17478f06ed6912612e9a14d17065c8). The evaluation covers 500 aligned questions across 11 databases. Every dialect has a prediction for every question.

| Dialect | Correct | Mismatch | Timeout | EX | Predictions |
|---|---:|---:|---:|---:|---|
| SQLite 3.49.1 | 378 | 122 | 0 | 75.60% | [JSONL](sqlite-predictions.jsonl) |
| MySQL 8.4.0 | 360 | 139 | 1 | 72.00% | [JSONL](mysql-predictions.jsonl) |
| PostgreSQL 14.12 | 369 | 131 | 0 | 73.80% | [JSONL](postgresql-predictions.jsonl) |
| **Overall** | **1,107** | **392** | **1** | **73.80%** | [Per-question scores](per-question.csv) |

[Database breakdown](per-database.csv) · [Scoring manifest](scoring-manifest.json) · [Replay script](replay.py) · [Earlier SQLite-only submission](https://github.com/zhangweiooy/cervus-bird-mini-dev-2026/tree/b334553065a3d2016427d4e6e09ae4bdd150fe44)

## Method and scope

This run used Cervus MCP with an external agent configured to use `deepseek-v4.1-flash`. The earlier SQLite-only entry used the native Cervus service. We could not independently verify the backend model for every call. The agent used each question and its official evidence, obtained database-specific semantic context via Cervus MCP, proposed a structured relational plan and reviewed the resulting SQL and typed parameters. Cervus validated and compiled the plans. We selected this completed 500-question SQLite run from earlier development runs as the starting point. Its SQLite predictions were frozen on November 26, 2026.

Each SQLite plan was reused for both server dialects. The compiler checked target-specific schema and semantic bindings, adapted physical representations and emitted SQL with bound literals. The evaluation therefore uses 500 shared plans, with correlated results across dialects. No additional model generation was used for the two target dialects.

This is a development-set result. Mini-Dev feedback informed semantic source work and compiler changes. In particular, after inspecting cross-dialect failures, we added calendar arithmetic, date and timezone handling, SQLite-compatible integer conversion for directly bound text columns, and decimal representation for terminal rounded projections. In MySQL, direct ratios of approximate measures can retain floating-point output. The output typing policy was refined after examining strict EX differences on the development split. We reran the entire set with the updated compiler, retaining the original SQLite statements. The SQL files contain the final outputs of that run, with no per-question selection between compiler versions. The materials reproduce scoring from predictions. Reconstructing the original agent sessions and private compiler build is outside their scope.

## Strict execution accuracy

We used the upstream [evaluation_ex.py](https://github.com/bird-bench/mini_dev/blob/1c49a375e76c471e218564da3f4617513d33e371/evaluation/evaluation_ex.py) and [evaluation_utils.py](https://github.com/bird-bench/mini_dev/blob/1c49a375e76c471e218564da3f4617513d33e371/evaluation/evaluation_utils.py). The harness paired by dialect, database and question ID and replaced the example connection factory with isolated database connections. The original execute_model, execute_sql and calculate_ex functions performed prediction-first execution and Python set equality on raw driver rows. Row order and duplicate multiplicity do not matter. Column order matters. We applied no additional value normalization, tolerance, column permutation or score overrides.

A prediction and reference shared 30 seconds. MySQL question 486 was the only timeout and scored zero. The denominator includes every question. We used up to two concurrent pairs per dialect. Replays may vary with machine load. MySQL sessions used UTC and PostgreSQL sessions used Asia/Hong_Kong. Earlier diagnostic scores with canonicalized values are excluded.

## Replay

Use Python 3.12 with SQLite 3.49.1 and install `PyMySQL==1.1.1 psycopg2-binary==2.9.9 func-timeout==4.3.5`. Download the pinned dataset's three data JSONL files. Obtain the 2026 database fixtures matching the manifest. The SQLite toxicology file must match the Harbor seed. Restore the MySQL and PostgreSQL seed dumps from the listed images into isolated servers, one database per db_id. Use dedicated read-only accounts with SELECT access. Only run predictions in isolated environments.

Clone the official evaluator and run from this report directory. Replace DATA and SQLITE_ROOT with local paths. SQLite files are expected under SQLITE_ROOT/db_id/db_id.sqlite. For each server set BIRD_DB_CONFIG to a JSON object with host, port, user and password supplied privately for that dialect. Database names and time zones are set by the harness.

```sh
git clone https://github.com/bird-bench/mini_dev.git
git -C mini_dev checkout 1c49a375e76c471e218564da3f4617513d33e371
python replay.py sqlite mini_dev/evaluation DATA --sqlite-root SQLITE_ROOT
python replay.py mysql mini_dev/evaluation DATA
python replay.py postgresql mini_dev/evaluation DATA
```

Use a byte-preserving checkout for evaluator hashes. Add `--check-only` to verify the evaluator, references and prediction files before connecting. Each JSONL prediction contains question_id, db_id and sql. The manifest records the pinned files and database seeds. Per-question scores include SQL digests for independent verification.
