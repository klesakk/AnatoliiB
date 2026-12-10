#!/usr/bin/env python3
import sys
import config, db
import services.ton_trading as TT

M = sys.argv[1]
cfg = config.load()
conn = db.connect(cfg.db_path)
print("venue", TT._venue(M))
try:
    print("BUY", TT.buy(conn, cfg, 10, M, 20_000_000))
except Exception as e:
    print("BUY ERR", type(e).__name__, e)
row, _ = TT._phrase(conn, cfg, 10)
have = TT.token_balance(row["address"], M)
print("have", have)
if have > 0:
    try:
        print("SELL", TT.sell(conn, cfg, 10, M, have))
    except Exception as e:
        print("SELL ERR", type(e).__name__, e)
