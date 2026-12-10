"""Time a full position card: metrics cold/warm and PNG render."""
import asyncio
import sqlite3
import time
import config
import tg

UID = 1102548374

c = sqlite3.connect(config.load().db_path, timeout=5)
c.row_factory = sqlite3.Row
row = c.execute("SELECT id, mint FROM positions WHERE status = 'open' ORDER BY id DESC LIMIT 1").fetchone()
c.close()
pid = row["id"]
print("pid", pid, row["mint"])


async def main():
    for i in range(2):
        t = time.time()
        m = await tg.pos_metrics(UID, pid, "15")
        print("metrics%d %.0fms keys %d" % (i, (time.time() - t) * 1000, len(m or {})))
    m = await tg.pos_metrics(UID, pid, "15")
    import services.chart as CH
    t = time.time()
    p = CH.pos_chart(m.get("closes") or [], float(m.get("entry_ton") or 0),
                     float(m.get("px_ton") or 0), "T", "15", float(m.get("pnl") or 0),
                     float(m.get("spent") or 1), float(m.get("worth") or 1),
                     sig="ton:x", info=m, tokens=1.0)
    print("render %.0fms" % ((time.time() - t) * 1000), p)


asyncio.run(main())
