#!/usr/bin/env python3
import sys
import config, db
import services.ton_trading as TT

MINT = "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
AMT = int(sys.argv[1]) if len(sys.argv) > 1 else 170_000_000_000
cfg = config.load()
conn = db.connect(cfg.db_path)
print("balance", TT.token_balance(TT._phrase(conn, cfg, 10)[0]["address"], MINT))
try:
    print("OK", TT.sell_dedust(conn, cfg, 10, MINT, AMT))
except Exception as e:
    print("ERR", type(e).__name__, e)
