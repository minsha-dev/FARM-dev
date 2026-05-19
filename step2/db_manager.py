"""SQLite DB 관리 모듈"""

import sqlite3
from pathlib import Path
from typing import Any


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS files (
    id                INTEGER PRIMARY KEY,
    raw_file_name     TEXT NOT NULL,
    exec_date         TEXT,
    exec_year         INTEGER,
    exec_month        INTEGER,
    action_item       TEXT,
    category          TEXT,
    is_final          INTEGER DEFAULT 0,
    final_reason      TEXT,
    version_raw       TEXT,
    version_number    INTEGER DEFAULT 0,
    importance        TEXT,
    extension         TEXT,
    relative_dir      TEXT,
    full_path         TEXT,
    size_bytes        INTEGER,
    modified_datetime TEXT
);
"""

CREATE_META_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS scan_meta (
    key   TEXT PRIMARY KEY,
    value TEXT
);
"""

UPSERT_SQL = """
INSERT OR REPLACE INTO files (
    id, raw_file_name, exec_date, exec_year, exec_month,
    action_item, category, is_final, final_reason,
    version_raw, version_number, importance,
    extension, relative_dir, full_path, size_bytes, modified_datetime
) VALUES (
    :id, :raw_file_name, :exec_date, :exec_year, :exec_month,
    :action_item, :category, :is_final, :final_reason,
    :version_raw, :version_number, :importance,
    :extension, :relative_dir, :full_path, :size_bytes, :modified_datetime
);
"""


class DBManager:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._conn: sqlite3.Connection | None = None

    def _get_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
        return self._conn

    def initialize(self) -> None:
        conn = self._get_conn()
        conn.execute(CREATE_TABLE_SQL)
        conn.execute(CREATE_META_TABLE_SQL)
        conn.commit()

    def save_scan_meta(self, scan_info: dict) -> None:
        conn = self._get_conn()
        for k, v in scan_info.items():
            conn.execute(
                "INSERT OR REPLACE INTO scan_meta (key, value) VALUES (?, ?)",
                (k, str(v)),
            )
        conn.commit()

    def insert_files(self, files: list[dict]) -> int:
        conn = self._get_conn()
        rows = [_to_db_row(f) for f in files]
        conn.executemany(UPSERT_SQL, rows)
        conn.commit()
        return len(rows)

    def summary(self) -> dict:
        conn = self._get_conn()
        total = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
        finals = conn.execute("SELECT COUNT(*) FROM files WHERE is_final=1").fetchone()[0]
        by_importance = {
            row[0]: row[1]
            for row in conn.execute(
                "SELECT importance, COUNT(*) FROM files GROUP BY importance"
            ).fetchall()
        }
        by_category = conn.execute(
            "SELECT category, COUNT(*) FROM files GROUP BY category ORDER BY COUNT(*) DESC"
        ).fetchall()
        return {
            "total": total,
            "finals": finals,
            "by_importance": by_importance,
            "top_categories": [(r[0], r[1]) for r in by_category[:10]],
        }

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None


def _to_db_row(f: dict) -> dict:
    return {
        "id": f["id"],
        "raw_file_name": f["file_name"],
        "exec_date": f.get("exec_date"),
        "exec_year": f.get("exec_year"),
        "exec_month": f.get("exec_month"),
        "action_item": f.get("action_item"),
        "category": f.get("category"),
        "is_final": f.get("is_final", 0),
        "final_reason": f.get("final_reason"),
        "version_raw": f.get("version_raw"),
        "version_number": f.get("version_number", 0),
        "importance": f.get("importance"),
        "extension": f.get("extension"),
        "relative_dir": f.get("relative_dir"),
        "full_path": f.get("full_path"),
        "size_bytes": f.get("size_bytes"),
        "modified_datetime": f.get("modified_datetime"),
    }
