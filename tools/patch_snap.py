import pathlib

P = pathlib.Path("services/positions.py")
s = P.read_text(encoding="utf-8")
old = "import services.pricing as P"
assert s.count(old) == 1, "import"
s = s.replace(old, "import time\n\nimport services.pricing as P")
old = '''def pnl_pct(rpc, row):'''
assert s.count(old) == 1, "anchor"
s = s.replace(old, '''def record_price(conn, mint: str, px: float, every: float = 15.0) -> None:
    if px <= 0 or not mint:
        return
    try:
        last = conn.execute("SELECT ts FROM price_snap WHERE mint = ?"
                            " ORDER BY ts DESC LIMIT 1", (mint,)).fetchone()
        if last and time.time() - float(last[0]) < every:
            return
        conn.execute("INSERT INTO price_snap (mint, ts, px) VALUES (?,?,?)",
                     (mint, time.time(), float(px)))
    except Exception:
        pass


def candles_from_samples(conn, mint: str, tf_min: int, limit: int = 90) -> list:
    """Свечи из собственных замеров цены, когда внешней истории мало."""
    step = max(60, int(tf_min) * 60)
    now = int(time.time())
    start = now - step * limit
    rows = conn.execute("SELECT ts, px FROM price_snap WHERE mint = ? AND ts >= ?"
                        " ORDER BY ts", (mint, start)).fetchall()
    buckets = {}
    for ts, px in rows:
        b = int(ts) // step * step
        cur = buckets.get(b)
        if not cur:
            buckets[b] = [px, px, px, px]
        else:
            cur[1] = max(cur[1], px)
            cur[2] = min(cur[2], px)
            cur[3] = px
    return [{"o": v[0], "h": v[1], "l": v[2], "c": v[3]} for _, v in sorted(buckets.items())]


def pnl_pct(rpc, row):''')
P.write_text(s, encoding="utf-8")
print("patched positions")
