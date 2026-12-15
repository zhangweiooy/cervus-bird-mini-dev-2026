"""Replay one dialect against an isolated, locally provisioned set of BIRD databases."""
import argparse
import hashlib
import json
import os
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "scoring-manifest.json").read_bytes())


def checked(path, expected):
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected content in {path}")


def by_id(path):
    rows = [json.loads(line) for line in path.read_bytes().splitlines()]
    if len(rows) != 500 or [r["question_id"] for r in sorted(rows, key=lambda r: r["question_id"])] != list(range(500)):
        raise ValueError("Expected 500 unique question IDs")
    return {r["question_id"]: r for r in rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialect", choices=("sqlite", "mysql", "postgresql"))
    parser.add_argument("evaluator", type=Path, help="Official evaluation directory")
    parser.add_argument("data", type=Path, help="Directory with mini_dev_{dialect}.jsonl")
    parser.add_argument("--sqlite-root", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    d = args.dialect
    for name, expected in MANIFEST["evaluator"]["files"].items():
        checked(args.evaluator / name, expected)
    sys.path.insert(0, str(args.evaluator.resolve()))
    import evaluation_ex as ex
    import evaluation_utils as eu
    pred = ROOT / (d + "-predictions.jsonl")
    ref = args.data / ("mini_dev_" + d + ".jsonl")
    checked(pred, MANIFEST["predictions"][d])
    checked(ref, MANIFEST["references"][d])
    predictions, references = by_id(pred), by_id(ref)
    for i, r in predictions.items():
        if references[i]["db_id"] != r["db_id"] or not r["sql"].strip():
            raise ValueError(i)
    if args.check_only:
        print(d, "500 inputs verified")
        return
    if d == "sqlite":
        for db, digest in MANIFEST["sqlite_files"].items():
            checked(args.sqlite_root / db / (db + ".sqlite"), digest)
    else:
        config = json.loads(os.environ["BIRD_DB_CONFIG"])

    def connect(dialect, db):
        if dialect == "SQLite":
            path = args.sqlite_root / db / (db + ".sqlite")
            return sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
        if dialect == "MySQL":
            return eu.pymysql.connect(**config, database=db, charset="utf8mb4",
                                      init_command="SET SESSION time_zone = '+00:00'")
        return eu.psycopg2.connect(**config, dbname=db, options="-c timezone=Asia/Hong_Kong",
                                   client_encoding="UTF8")

    eu.connect_db = connect
    name = {"sqlite": "SQLite", "mysql": "MySQL", "postgresql": "PostgreSQL"}[d]
    total = 0
    for i in range(500):
        row = predictions[i]
        result = ex.execute_model(row["sql"], references[i]["SQL"], row["db_id"], i, 30, name)
        print(json.dumps(result), flush=True)
        total += result["res"]
    print(d, total, "/ 500", file=sys.stderr)


if __name__ == "__main__":
    main()
