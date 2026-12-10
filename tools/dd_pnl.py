#!/usr/bin/env python3
import asyncio
import config, db
import tg

cfg = config.load()
conn = db.connect(cfg.db_path)
r = conn.execute("SELECT id FROM positions WHERE status='open' ORDER BY id DESC LIMIT 1").fetchone()
m = asyncio.run(tg.pos_metrics(1102548374, r[0]))
en, px, pnl = m["entry_ton"], m["px_ton"], m["pnl"]
print("entry", en, "px", px, "pnl", round(pnl, 2))
print("по цене", round((px / en - 1) * 100, 2) if en else None)
print("знак совпадает:", (px >= en) == (pnl >= 0))
