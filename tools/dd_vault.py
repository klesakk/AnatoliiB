#!/usr/bin/env python3
"""Find our swap tx on the vault by qid and print its exit code."""
import sys, requests
import services.ton as ton
import services.ton_trading as TT

QID = sys.argv[1] if len(sys.argv) > 1 else "1a26050dbc5"
VAULT = ton.raw(TT.DEDUST_VAULT_TON)


def s(v):
    if isinstance(v, dict):
        return v.get("address") or ""
    return str(v or "")


def body_of(m):
    return ((m.get("message_content") or {}).get("body") or "")


r = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": VAULT, "limit": 25, "include_msg_body": "true"},
                 timeout=20)
txs = (r.json() or {}).get("transactions") or []
print("txs on vault:", len(txs), "| looking for qid", QID)
hit = False
for t in txs:
    im = t.get("in_msg") or {}
    b = body_of(im)
    if QID not in b:
        continue
    hit = True
    print("\nnow:", t.get("now"),
          "| exit:", (t.get("compute_phase") or {}).get("exit_code"),
          "| aborted:", (t.get("description") or {}).get("aborted"))
    print("  from:", s(im.get("source")), "| value:", im.get("value"))
    print("  body:", b[:120])
    for m in t.get("out_msgs") or []:
        print("  out ->", s(m.get("destination")), "| value:", m.get("value"),
              "| bounced:", m.get("bounced"), "| body:", body_of(m)[:60])
    break
if not hit:
    print("не нашёл транзакцию с этим qid за последние 25")
