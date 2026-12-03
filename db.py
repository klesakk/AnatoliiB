import os, sqlite3
from pathlib import Path

def connect(db_path: str) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init(db_path: str) -> None:
    sql = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8-sig")
    with connect(db_path) as conn:
        conn.executescript(sql)
