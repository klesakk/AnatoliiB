#!/usr/bin/env python3
import sys
import config, db
import services.ton as ton
import services.ton_trading as TT

M = sys.argv[1]
cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, 10)
print("ton", ton.balance(row["address"]))
have = TT.token_balance(row["address"], M)
print("have", have)
if have <= 0:
    raise SystemExit("нет токена")
try:
    print("SELL", TT.sell(conn, cfg, 10, M, have))
except Exception as e:
    print("ERR", type(e).__name__, e)
print("ton after", ton.balance(row["address"]))
print("have after", TT.token_balance(row["address"], M))
