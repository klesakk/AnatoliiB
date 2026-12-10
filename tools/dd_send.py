#!/usr/bin/env python3
"""Send one DeDust buy and print hash, exit code and out messages."""
import sys, time
import config, db
import services.ton as ton
import services.ton_trading as TT
from pytoniq_core import begin_cell, Address

MINT = sys.argv[1] if len(sys.argv) > 1 else "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
NANO = int(sys.argv[2]) if len(sys.argv) > 2 else 20_000_000
WID = int(sys.argv[3]) if len(sys.argv) > 3 else 10

cfg = config.load()
conn = db.connect(cfg.db_path)
row, phrase = TT._phrase(conn, cfg, WID)
pool = TT.dedust_pool(MINT)
out = TT._dd_quote(pool, MINT, "", NANO)
limit = out * 7500 // 10000
qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
body = (begin_cell().store_uint(TT.OP_VAULT_NATIVE, 32).store_uint(qid, 64)
        .store_coins(NANO).store_address(Address(pool)).store_uint(0, 1)
        .store_coins(limit).store_maybe_ref(None)
        .store_ref(TT._dd_params()).end_cell())
print("pool:", pool)
print("body bits:", body.begin_parse().remaining_bits, "refs:", body.refs.__len__())
print("body hex:", body.to_boc().hex()[:220])
base = TT.token_balance(row["address"], MINT)
have = int(ton.balance(row["address"]) * TT.NANO)
r = TT._send(phrase, row["derivation_index"], ton.addr_friendly(TT.DEDUST_VAULT_TON),
             NANO + TT.DD_GAS, body, row["version"] or "", reserve=1_000_000,
             me=row["address"], have=have)
h = r.get("hash") or ""
print("hash:", h)
for _ in range(20):
    time.sleep(2)
    try:
        d = ton._get("/v2/blockchain/messages/%s/transaction" % h, None, 2, 0) or {}
    except Exception:
        d = {}
    if not d:
        continue
    print("exit:", (d.get("compute_phase") or {}).get("exit_code"),
          "| result:", (d.get("action_phase") or {}).get("result_code"),
          "| aborted:", bool((d.get("description") or {}).get("aborted")))
    for m in d.get("out_msgs") or []:
        dst = (m.get("destination") or {}).get("address")
        op = (m.get("message_content") or {}).get("decoded_body") or {}
        print("  ->", dst, "| op:", op.get("op") or (m.get("message_content") or {}).get("body", "")[:12])
    break
print("пришло:", TT.token_balance(row["address"], MINT) - base)
conn.close()
