import sqlite3
from datetime import datetime, timezone

def _now():
    return datetime.now(timezone.utc).isoformat()

def add(conn: sqlite3.Connection, client_id: int, wallet_id: int, mint: str,
        side: str, kind: str, target: float, symbol: str = "",
        lamports: int | None = None, pct: int | None = None) -> int:
    cur = conn.execute(
        """INSERT INTO orders (client_id, wallet_id, mint, symbol, side, kind, target, lamports, pct, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (client_id, wallet_id, mint, symbol, side, kind, target, lamports, pct, _now()))
    conn.commit()
    return cur.lastrowid

def list_for(conn: sqlite3.Connection, client_id: int) -> list:
    rows = conn.execute(
        "SELECT * FROM orders WHERE client_id = ? AND status = 'open' ORDER BY id DESC",
        (client_id,)).fetchall()
    return [dict(r) for r in rows]

def delete(conn: sqlite3.Connection, client_id: int, oid: int) -> None:
    conn.execute("DELETE FROM orders WHERE id = ? AND client_id = ?", (oid, client_id))
    conn.commit()

def due(conn: sqlite3.Connection) -> list:
    return [dict(r) for r in conn.execute("SELECT * FROM orders WHERE status = 'open'").fetchall()]

def close(conn: sqlite3.Connection, oid: int, status: str = "filled") -> None:
    conn.execute("UPDATE orders SET status = ?, done_at = ? WHERE id = ?", (status, _now(), oid))
    conn.commit()
