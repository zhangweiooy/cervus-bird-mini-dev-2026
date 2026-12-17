# Cervus + DeepSeek-V4.1-Flash on BIRD Mini-Dev 2026

Cervus scored **1,107/1,500 (73.80% strict EX)** across the three dialects of [BIRD Mini-Dev 2026](https://huggingface.co/datasets/birdsql/bird_mini_dev/tree/5b256b5a9c17478f06ed6912612e9a14d17065c8). The evaluation covers 500 aligned questions across 11 databases. Every dialect has a prediction for every question.

| Dialect | Correct | Mismatch | Timeout | EX | Predictions |
|---|---:|---:|---:|---:|---|
| SQLite 3.49.1 | 378 | 122 | 0 | 75.60% | [JSONL](sqlite-predictions.jsonl) |
| MySQL 8.4.0 | 360 | 139 | 1 | 72.00% | [JSONL](mysql-predictions.jsonl) |
| PostgreSQL 14.12 | 369 | 131 | 0 | 73.80% | [JSONL](postgresql-predictions.jsonl) |
| **Overall** | **1,107** | **392** | **1** | **73.80%** | [Per-question scores](per-question.csv) |

[Database breakdown](per-database.csv) · [Scoring manifest](scoring-manifest.json) · [Replay script](replay.py)

## Method

With DeepSeek-V4.1-Flash configured, the model used each question, its official evidence and database context from Cervus MCP to propose a relational plan. Cervus validated the 500 plans and compiled each for SQLite, MySQL and PostgreSQL. We selected one complete SQLite run and reused its plans across dialects. Mini-Dev feedback informed the semantic context and compiler.

## Scoring

We used the [official EX evaluator](https://github.com/bird-bench/mini_dev/tree/1c49a375e76c471e218564da3f4617513d33e371/evaluation) with local database connections. Each prediction and reference shared a 30-second timeout. Timeouts scored zero. We compared raw result sets without rounding or rearranging columns.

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
