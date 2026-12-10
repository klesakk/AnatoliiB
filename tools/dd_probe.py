#!/usr/bin/env python3
import sys
import config, db
import services.ton_trading as TT

MINT = sys.argv[1] if len(sys.argv) > 1 else "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
NANO = int(sys.argv[2]) if len(sys.argv) > 2 else 20_000_000
cfg = config.load()
conn = db.connect(cfg.db_path)
try:
    print("OK", TT.buy_dedust(conn, cfg, 10, MINT, NANO))
except Exception as e:
    print("ERR", type(e).__name__, e)
