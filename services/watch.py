import sqlite3
from datetime import datetime, timezone

def _now():
    return datetime.now(timezone.utc).isoformat()

def fav_list(conn: sqlite3.Connection, client_id: int) -> list:
    rows = conn.execute(
        "SELECT mint, symbol, created_at FROM favorites WHERE client_id = ? ORDER BY id DESC",
        (client_id,)).fetchall()
    return [dict(r) for r in rows]

def fav_has(conn: sqlite3.Connection, client_id: int, mint: str) -> bool:
    return conn.execute("SELECT 1 FROM favorites WHERE client_id = ? AND mint = ?",
                        (client_id, mint)).fetchone() is not None

def fav_toggle(conn: sqlite3.Connection, client_id: int, mint: str, symbol: str = "") -> bool:
    if fav_has(conn, client_id, mint):
        conn.execute("DELETE FROM favorites WHERE client_id = ? AND mint = ?", (client_id, mint))
        conn.commit()
        return False
    conn.execute("INSERT OR IGNORE INTO favorites (client_id, mint, symbol, created_at) VALUES (?,?,?,?)",
                 (client_id, mint, symbol, _now()))
    conn.commit()
    return True

def alert_add(conn: sqlite3.Connection, client_id: int, mint: str, kind: str, target: float, symbol: str = "") -> int:
    cur = conn.execute(
        "INSERT INTO alerts (client_id, mint, symbol, kind, target, created_at) VALUES (?,?,?,?,?,?)",
        (client_id, mint, symbol, kind, target, _now()))
    conn.commit()
    return cur.lastrowid

def alert_list(conn: sqlite3.Connection, client_id: int) -> list:
    rows = conn.execute(
        "SELECT id, mint, symbol, kind, target FROM alerts WHERE client_id = ? AND active = 1 ORDER BY id DESC",
        (client_id,)).fetchall()
    return [dict(r) for r in rows]

def alert_del(conn: sqlite3.Connection, client_id: int, alert_id: int) -> None:
    conn.execute("DELETE FROM alerts WHERE id = ? AND client_id = ?", (alert_id, client_id))
    conn.commit()

def alert_due(conn: sqlite3.Connection) -> list:
    rows = conn.execute("SELECT * FROM alerts WHERE active = 1").fetchall()
    return [dict(r) for r in rows]

def alert_fire(conn: sqlite3.Connection, alert_id: int) -> None:
    conn.execute("UPDATE alerts SET active = 0, fired_at = ? WHERE id = ?", (_now(), alert_id))
    conn.commit()
