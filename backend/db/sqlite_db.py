import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Optional

from config import SQLITE_DB_PATH

MOCK_SQL = [
    """
    CREATE TABLE IF NOT EXISTS erp_fin_qtr_export (
        uid_record INTEGER PRIMARY KEY,
        dept_id_ref VARCHAR(10),
        rev_raw_m DECIMAL(10, 2),
        ebitda_adj_pct DECIMAL(5, 2),
        fs_yr INTEGER,
        fs_q INTEGER
    )
    """,
    "INSERT OR IGNORE INTO erp_fin_qtr_export (uid_record, dept_id_ref, rev_raw_m, ebitda_adj_pct, fs_yr, fs_q) VALUES (1, 'D_402', 45.50, 12.5, 2025, 3)",
    "INSERT OR IGNORE INTO erp_fin_qtr_export (uid_record, dept_id_ref, rev_raw_m, ebitda_adj_pct, fs_yr, fs_q) VALUES (2, 'D_819', 112.00, 24.0, 2025, 3)",
    "INSERT OR IGNORE INTO erp_fin_qtr_export (uid_record, dept_id_ref, rev_raw_m, ebitda_adj_pct, fs_yr, fs_q) VALUES (3, 'D_402', 48.20, 14.1, 2025, 4)",
    "INSERT OR IGNORE INTO erp_fin_qtr_export (uid_record, dept_id_ref, rev_raw_m, ebitda_adj_pct, fs_yr, fs_q) VALUES (4, 'D_819', 108.50, 22.5, 2025, 4)",
]

CONVERSATION_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS conversations (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id TEXT NOT NULL REFERENCES conversations(id),
        role TEXT NOT NULL,
        query TEXT,
        answer TEXT,
        route TEXT,
        steps TEXT,
        groundedness_score REAL,
        is_grounded INTEGER,
        created_at TEXT NOT NULL
    )
    """,
]

TABLE_SCHEMA_DESCRIPTION = """Table: erp_fin_qtr_export
Columns:
  - uid_record (INTEGER PRIMARY KEY): Unique record identifier
  - dept_id_ref (VARCHAR): Department ID reference (e.g. 'D_402', 'D_819')
  - rev_raw_m (DECIMAL): Revenue in millions of dollars
  - ebitda_adj_pct (DECIMAL): Adjusted EBITDA margin percentage
  - fs_yr (INTEGER): Fiscal Year (e.g. 2025)
  - fs_q (INTEGER): Fiscal Quarter (1-4)
"""


@contextmanager
def get_connection():
    conn = sqlite3.connect(str(SQLITE_DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_mock_data():
    with get_connection() as conn:
        cursor = conn.cursor()
        for stmt in MOCK_SQL:
            cursor.execute(stmt)
        for stmt in CONVERSATION_TABLES:
            cursor.execute(stmt)


def execute_sql_statements(statements: list[str]) -> int:
    executed = 0
    with get_connection() as conn:
        cursor = conn.cursor()
        for stmt in statements:
            cursor.execute(stmt)
            executed += 1
    return executed


def execute_readonly_query(sql: str) -> list[dict]:
    normalized = sql.strip().upper()
    if not normalized.startswith("SELECT"):
        raise ValueError("Only SELECT queries are allowed for read operations")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_table_names() -> list[str]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return [row[0] for row in cursor.fetchall()]


def is_db_initialized() -> bool:
    return "erp_fin_qtr_export" in get_table_names()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_conversation_tables():
    with get_connection() as conn:
        cursor = conn.cursor()
        for stmt in CONVERSATION_TABLES:
            cursor.execute(stmt)


def create_conversation(conv_id: str, title: str) -> dict:
    now = _now_iso()
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO conversations (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (conv_id, title, now, now),
        )
    return {"id": conv_id, "title": title, "created_at": now, "updated_at": now}


def save_message(
    conv_id: str,
    role: str,
    query: Optional[str] = None,
    answer: Optional[str] = None,
    route: Optional[str] = None,
    steps_list: Optional[list] = None,
    groundedness_score: Optional[float] = None,
    is_grounded: Optional[bool] = None,
):
    now = _now_iso()
    steps_json = json.dumps(steps_list) if steps_list else None
    is_grounded_int = int(is_grounded) if is_grounded is not None else None
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO messages
               (conversation_id, role, query, answer, route, steps, groundedness_score, is_grounded, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (conv_id, role, query, answer, route, steps_json, groundedness_score, is_grounded_int, now),
        )
        conn.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?",
            (now, conv_id),
        )


def list_conversations(limit: int = 50) -> list[dict]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, title, created_at, updated_at FROM conversations ORDER BY updated_at DESC LIMIT ?",
            (limit,),
        )
        return [dict(row) for row in cursor.fetchall()]


def get_conversation_messages(conv_id: str) -> list[dict]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, conversation_id, role, query, answer, route, steps, groundedness_score, is_grounded, created_at FROM messages WHERE conversation_id = ? ORDER BY id ASC",
            (conv_id,),
        )
        rows = []
        for row in cursor.fetchall():
            d = dict(row)
            if d.get("steps"):
                d["steps"] = json.loads(d["steps"])
            if d.get("is_grounded") is not None:
                d["is_grounded"] = bool(d["is_grounded"])
            rows.append(d)
        return rows


def get_conversation(conv_id: str) -> Optional[dict]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, created_at, updated_at FROM conversations WHERE id = ?", (conv_id,))
        row = cursor.fetchone()
        if row is None:
            return None
        return dict(row)
