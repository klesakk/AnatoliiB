import os, sqlite3
from pathlib import Path

def connect(db_path: str) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn

def init(db_path: str) -> None:
    sql = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8-sig")
    with connect(db_path) as conn:
        conn.executescript(sql)
