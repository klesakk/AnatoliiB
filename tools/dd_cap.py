#!/usr/bin/env python3
import asyncio
import config, db
import tg

cfg = config.load()
conn = db.connect(cfg.db_path)
r = conn.execute("SELECT id, mint FROM positions WHERE status='open' ORDER BY id DESC LIMIT 1").fetchone()
print("pid", r[0] if r else None)
if r:
    m = asyncio.run(tg.pos_metrics(1102548374, r[0]))
    print("keys", sorted(m.keys()) if m else None)
    print("ex", m.get("ex") if m else None)
    print("---")
    print(tg.pos_caption(m) if m else "нет метрик")
