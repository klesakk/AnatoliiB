#!/usr/bin/env python3
"""Wallet's last txs with out messages: destination, hash, bounced."""
import sys, requests
import services.ton as ton
import services.ton_trading as TT
import config, db

WID = int(sys.argv[1]) if len(sys.argv) > 1 else 10
cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, WID)
print("vault used:", ton.addr_friendly(TT.DEDUST_VAULT_TON))
print("wallet:", row["address"], "| balance:", ton.balance(row["address"]))


def s(v):
    return (v.get("address") if isinstance(v, dict) else str(v or "")) or ""


r = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": ton.raw(row["address"]), "limit": 5,
                         "include_msg_body": "true"}, timeout=15)
for t in (r.json() or {}).get("transactions") or []:
    im = t.get("in_msg") or {}
    print("\nnow:", t.get("now"), "| exit:", (t.get("compute_phase") or {}).get("exit_code"))
    print("  in from:", s(im.get("source")), "| value:", im.get("value"))
    for m in t.get("out_msgs") or []:
        print("  out ->", s(m.get("destination")), "| value:", m.get("value"),
              "| bounced:", m.get("bounced"), "| hash:", m.get("hash"))
conn.close()
