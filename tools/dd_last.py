#!/usr/bin/env python3
"""Last transactions of the test wallet: exit codes, in/out messages."""
import sys, requests
import services.ton as ton
import services.ton_trading as TT

WID = int(sys.argv[1]) if len(sys.argv) > 1 else 10
import config, db
cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, WID)
addr = ton.raw(row["address"])
print("wallet:", row["address"], "| balance:", ton.balance(row["address"]))
r = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": addr, "limit": 6, "include_msg_body": "true"},
                 timeout=15)
for t in (r.json() or {}).get("transactions") or []:
    cp = (t.get("compute_phase") or {}).get("exit_code")
    im = t.get("in_msg") or {}
    src = (im.get("source") or {}).get("address")
    body = (im.get("message_content") or {}).get("body") or ""
    print("\nnow:", t.get("now"), "| exit:", cp,
          "| aborted:", (t.get("description") or {}).get("aborted"))
    print("  in:", src, "| value:", im.get("value"), "| body:", body[:24])
    for m in t.get("out_msgs") or []:
        d = (m.get("destination") or {}).get("address")
        print("  out ->", d, "| value:", m.get("value"),
              "| bounced:", m.get("bounced"),
              "| body:", ((m.get("message_content") or {}).get("body") or "")[:24])
conn.close()
