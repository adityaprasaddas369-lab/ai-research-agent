import sqlite3
import json
import os

from datetime import datetime, timezone
from contextlib import closing


def connect_database(db_path=None):

    path = db_path or os.getenv(
        "AI_RESEARCH_DB_PATH",
        "research_history.db"
    )

    connection = sqlite3.connect(path, timeout=5)
    connection.row_factory = sqlite3.Row

    connection.execute("""
        CREATE TABLE IF NOT EXISTS research_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            question TEXT NOT NULL,
            status TEXT NOT NULL,
            response_time REAL NOT NULL,
            report_json TEXT NOT NULL
        )
    """)

    connection.commit()

    return connection


def save_run(result, elapsed, db_path=None):

    report = {
        "findings": result.get("findings", []),
        "sources": [
            {
                "source_id": paper.get("source_id"),
                "title": paper.get("title"),
                "url": paper.get("url")
            }
            for paper in result.get("evidence", [])
        ]
    }

    with closing(connect_database(db_path)) as connection:

        with connection:

            cursor = connection.execute("""
                INSERT INTO research_runs (
                    created_at,
                    question,
                    status,
                    response_time,
                    report_json
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                datetime.now(timezone.utc).isoformat(),
                result["question"],
                result["report_status"],
                elapsed,
                json.dumps(report)
            ))

            return cursor.lastrowid


def list_runs(limit=20, db_path=None):

    limit = min(max(limit, 1), 100)

    with closing(connect_database(db_path)) as connection:

        rows = connection.execute("""
            SELECT id, created_at, question,
                   status, response_time
            FROM research_runs
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]


def get_run(run_id, db_path=None):

    with closing(connect_database(db_path)) as connection:

        row = connection.execute("""
            SELECT *
            FROM research_runs
            WHERE id = ?
        """, (run_id,)).fetchone()

        if row is None:
            return None

        result = dict(row)

        result["report"] = json.loads(
            result.pop("report_json")
        )

        return result


if __name__ == "__main__":

    with closing(connect_database()):
        print("Research history database initialized.")

    print("Saved research runs:", len(list_runs()))