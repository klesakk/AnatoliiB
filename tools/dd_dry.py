#!/usr/bin/env python3
import config, db
import services.ton as ton
import services.ton_trading as TT

M = "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, 10)
pool = TT.dedust_pool(M)
jv = TT._dd_jetton_vault(M)
amt = 170_000_000_000
out = TT._dd_quote(pool, M, M, amt)
print("pool", pool)
print("jetton_vault", jv)
print("balance", ton.balance(row["address"]))
print("sell", amt, "-> ton raw", out, "=", out / 1e9, "TON")
print("need value", (TT.DD_GAS + 50_000_000) / 1e9)
