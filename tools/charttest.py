"""Render one position chart and report bar composition."""
import json
import sqlite3
import config
import services.chart as CH

c = sqlite3.connect(config.load().db_path, timeout=5)
c.row_factory = sqlite3.Row
row = c.execute("SELECT mint, ex FROM positions WHERE status = 'open' ORDER BY id DESC LIMIT 1").fetchone()
c.close()
if not row:
    raise SystemExit("нет открытых позиций")
mint = row["mint"]
try:
    pool = (json.loads(row["ex"] or "{}") or {}).get("pair") or ""
except Exception:
    pool = ""
pool = pool or CH.resolve(mint, "ton")
print("mint", mint)
print("pool", pool)
d = CH.candles(pool, "15", 90, "ton")
real = [x for x in d if not x.get("f") and x.get("h") != x.get("l")]
print("bars", len(d), "real", len(real), "flat", len(d) - len(real))
ep = float(real[0]["c"]) if real else 0.0
cp = float(d[-1]["c"]) if d else 0.0
print(CH.pos_chart(d, ep, cp, "TEST", "15", 0.0, 1.0, 1.0, sig="ton:test", tokens=1.0))
