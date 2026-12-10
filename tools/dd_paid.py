#!/usr/bin/env python3
import time
import config, db
import services.ton_trading as TT

cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, 10)
print("paid 300s", TT._dd_paid(row["address"], int(time.time()) - 300))
print("excess 300s", TT._dd_excess(row["address"], int(time.time()) - 300))
