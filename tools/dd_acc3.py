#!/usr/bin/env python3
import base64, requests
from pytoniq_core import Address, Cell

A = Address("EQA0GIj1YIwcp0VjyJkncmssKI72XrJC__lNrNACiR-cuU9D")
raw = "%d:%s" % (A.wc, A.hash_part.hex())
print("raw", raw)
r = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": raw, "limit": 8, "include_msg_body": "true"},
                 timeout=30)
print("status", r.status_code)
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
    print("op", op, "from", (im.get("source") or "")[:20],
          "val", im.get("value"), "exit", cp.get("exit_code"))
