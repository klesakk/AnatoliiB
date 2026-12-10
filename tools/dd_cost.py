#!/usr/bin/env python3
import time
import config, db
import services.ton as ton
import services.ton_trading as TT

M = "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, 10)
b0 = ton.balance(row["address"])
print("before", b0)
try:
    print(TT.buy_dedust(conn, cfg, 10, M, 20_000_000))
except Exception as e:
    print("ERR", type(e).__name__, e)
for i in range(7):
    time.sleep(5)
    print(i, ton.balance(row["address"]))
