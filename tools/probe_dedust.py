#!/usr/bin/env python3
"""Probe a direct DeDust buy: print quote, hash and compute exit_code."""
import sys, time
import config, db
import services.ton as ton
import services.ton_trading as TT

MINT = sys.argv[1] if len(sys.argv) > 1 else "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
NANO = int(sys.argv[2]) if len(sys.argv) > 2 else 20_000_000
WID = int(sys.argv[3]) if len(sys.argv) > 3 else 10

cfg = config.load()
conn = db.connect(cfg.db_path)
row, phrase = TT._phrase(conn, cfg, WID)
pool = TT.dedust_pool(MINT)
print("pool:", pool or "-")
if not pool:
    raise SystemExit("пул не найден")
print("quote:", TT._dd_quote(pool, MINT, "", NANO))
base = TT.token_balance(row["address"], MINT)
r = TT.buy_dedust(conn, cfg, WID, MINT, NANO, 2500)
h = r.get("hash") or ""
print("hash:", h)
for _ in range(15):
    time.sleep(2)
    try:
        d = ton._get("/v2/blockchain/messages/%s/transaction" % h, None, 2, 0) or {}
    except Exception:
        d = {}
    if d:
        print("exit:", (d.get("compute_phase") or {}).get("exit_code"),
              "result:", (d.get("action_phase") or {}).get("result_code"),
              "aborted:", bool((d.get("description") or {}).get("aborted")))
        break
else:
    print("exit: транзакция не нашлась за 30 с")
try:
    print("пришло:", TT.token_balance(row["address"], MINT) - base)
except Exception as e:
    print("баланс не прочитался:", e)
conn.close()
