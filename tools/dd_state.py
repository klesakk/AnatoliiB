#!/usr/bin/env python3
import config, db
import services.ton as ton
import services.ton_trading as TT

M = "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, 10)
print("ton", ton.balance(row["address"]))
print("tokens", TT.token_balance(row["address"], M))
