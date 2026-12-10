#!/usr/bin/env python3
import config, db
import services.ton as ton
import services.ton_trading as TT

cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, 10)
r = ton._get("/v2/blockchain/accounts/%s/transactions" % row["address"],
             {"limit": 3}, 2, 0) or {}
print("type", type(r).__name__, list(r.keys())[:6])
for t in (r.get("transactions") or [])[:2]:
    print("keys", sorted(t.keys()))
    im = t.get("in_msg") or {}
    print("in keys", sorted(im.keys())[:12], "op", im.get("op_code"))
