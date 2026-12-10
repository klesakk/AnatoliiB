#!/usr/bin/env python3
import sys
import config, db
import services.ton as ton
import services.ton_trading as TT

WID = int(sys.argv[1]) if len(sys.argv) > 1 else 10
cfg = config.load()
conn = db.connect(cfg.db_path)
row, _ = TT._phrase(conn, cfg, WID)
a = row["address"]
print("addr:", a)
print("balance:", ton.balance(a))
r = ton._get("/v2/blockchain/accounts/%s/transactions" % a, {"limit": 6}, 2, 0) or {}
for t in (r.get("transactions") or []):
    im = t.get("in_msg") or {}
    cp = t.get("compute_phase") or {}
    print("lt", t.get("lt"), "succ", t.get("success"), "exit", cp.get("exit_code"))
    print("  in op", im.get("op_code"), im.get("decoded_op_name"),
          "->", (im.get("destination") or {}).get("address"), "val", im.get("value"))
    for om in (t.get("out_msgs") or []):
        print("  out ->", (om.get("destination") or {}).get("address"),
              "op", om.get("op_code"), om.get("decoded_op_name"))
