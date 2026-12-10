"""Measure candles() latency per timeframe, cold and warm."""
import sqlite3
import time
import config
import services.chart as CH

c = sqlite3.connect(config.load().db_path, timeout=5)
c.row_factory = sqlite3.Row
row = c.execute("SELECT mint FROM positions WHERE status = 'open' ORDER BY id DESC LIMIT 1").fetchone()
c.close()
mint = row["mint"]
pool = CH.resolve(mint, "ton")
print("pool", pool)
for tf in ("1", "5", "15", "60", "240", "D"):
    t = time.time()
    a = CH.candles(pool, tf, 90, "ton")
    cold = (time.time() - t) * 1000
    t = time.time()
    b = CH.candles(pool, tf, 90, "ton")
    warm = (time.time() - t) * 1000
    real = [x for x in a if not x.get("f") and x.get("h") != x.get("l")]
    print("%-4s bars %3d real %3d cold %6.0fms warm %5.1fms" % (tf, len(a), len(real), cold, warm))
