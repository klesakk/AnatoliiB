#!/usr/bin/env python3
import requests

POOL = "0:da138320265af05ff498336a78354c2f425bebc36ebe4c82c295e3702f4424b9"
U = "https://toncenter.com/api/v3/transactions"

r = requests.get(U, params={"account": POOL, "limit": 6, "include_msg_body": "true"},
                 timeout=30)
for t in (r.json() or {}).get("transactions") or []:
    im = t.get("in_msg") or {}
    cp = (t.get("description") or {}).get("compute_ph") or {}
    print("IN", (im.get("source") or "")[:18], "val", im.get("value"),
          "exit", cp.get("exit_code"))
    for om in t.get("out_msgs") or []:
        print("   OUT", (om.get("destination") or "")[:18], om.get("value"),
              om.get("op_code"))
