DEFAULT_MAX_POSITION = 200_000_000
DEFAULT_DAILY_VOLUME = 2_000_000_000
DEFAULT_AUTOWITHDRAW_MIN = 1_000_000_000
DEFAULT_SL = 15.0
DEFAULT_TP = 60.0

FIELDS = {
    "max": "max_position_lamports",
    "daily": "daily_volume_lamports",
    "auto": "autowithdraw_min",
}

PCT_FIELDS = {
    "sl": "stop_loss_pct",
    "tp": "take_profit_pct",
}

def max_position(conn, client_id: int) -> int:
    row = conn.execute(
        "SELECT max_position_lamports FROM limits WHERE client_id = ?",
        (client_id,)).fetchone()
    return row["max_position_lamports"] if row else DEFAULT_MAX_POSITION

def daily_volume(conn, client_id: int) -> int:
    row = conn.execute(
        """SELECT COALESCE(SUM(p.spent_lamports), 0) AS v FROM positions p
           JOIN wallets w ON w.id = p.wallet_id
           WHERE w.client_id = ? AND date(p.opened_at) = date('now')""",
        (client_id,)).fetchone()
    return row["v"]

def daily_limit(conn, client_id: int) -> int:
    row = conn.execute(
        "SELECT daily_volume_lamports FROM limits WHERE client_id = ?",
        (client_id,)).fetchone()
    return row["daily_volume_lamports"] if row else DEFAULT_DAILY_VOLUME

def check_daily(conn, client_id: int, lamports: int) -> None:
    used = daily_volume(conn, client_id)
    limit = daily_limit(conn, client_id)
    if used + lamports > limit:
        raise ValueError(f"дневной лимит: потрачено {used / 1e9:.4f} из {limit / 1e9:.4f} SOL")

def autowithdraw_min(conn, client_id: int) -> int:
    row = conn.execute(
        "SELECT autowithdraw_min FROM limits WHERE client_id = ?",
        (client_id,)).fetchone()
    return row["autowithdraw_min"] if row else DEFAULT_AUTOWITHDRAW_MIN

def stop_loss(conn, client_id: int) -> float:
    row = conn.execute(
        "SELECT stop_loss_pct FROM limits WHERE client_id = ?",
        (client_id,)).fetchone()
    return row["stop_loss_pct"] if row else DEFAULT_SL

def take_profit(conn, client_id: int) -> float:
    row = conn.execute(
        "SELECT take_profit_pct FROM limits WHERE client_id = ?",
        (client_id,)).fetchone()
    return row["take_profit_pct"] if row else DEFAULT_TP

def ensure_row(conn, client_id: int) -> None:
    conn.execute("INSERT OR IGNORE INTO limits (client_id) VALUES (?)", (client_id,))
    conn.commit()

def get_all(conn, client_id: int):
    ensure_row(conn, client_id)
    return conn.execute("SELECT * FROM limits WHERE client_id = ?", (client_id,)).fetchone()

def set_value(conn, client_id: int, field: str, lamports: int) -> None:
    col = FIELDS[field]
    ensure_row(conn, client_id)
    conn.execute(f"UPDATE limits SET {col} = ? WHERE client_id = ?", (lamports, client_id))
    conn.commit()

def set_pct(conn, client_id: int, field: str, pct: float) -> None:
    col = PCT_FIELDS[field]
    ensure_row(conn, client_id)
    conn.execute(f"UPDATE limits SET {col} = ? WHERE client_id = ?", (pct, client_id))
    conn.commit()