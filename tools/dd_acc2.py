#!/usr/bin/env python3
import base64, requests
from pytoniq_core import Cell

A = "0:0d06223d518230729d158f2269c22f003bbb2d2f52a7e57a11450d84d5454576"
r = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": A, "limit": 6, "include_msg_body": "true"},
                 timeout=30)
for t in (r.json() or {}).get("transactions") or []:
    im = t.get("in_msg") or {}
    b = ((im.get("message_content") or {}).get("body") or "")
    op = "?"
    try:
        c = Cell.one_from_boc(base64.b64decode(b + "=" * (-len(b) % 4)))
        op = "%08x" % c.begin_parse().load_uint(32)
    except Exception:
        pass
    cp = (t.get("description") or {}).get("compute_ph") or {}
    print("op", op, "from", (im.get("source") or "")[:16],
          "val", im.get("value"), "exit", cp.get("exit_code"))
