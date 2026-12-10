#!/usr/bin/env python3
import base64, requests
from pytoniq_core import Cell

ROUTER = "0:dae153a74d894bbc32748198cd626e4f5df4a69ad2fa56ce80fc2644b5708d20"
W = "0:9722b4b6e1388e5c9044b540e50fdbaaa34ed3c1f5b352bbb65c5312f7edb1b9"


def raw(m):
    b = ((m or {}).get("message_content") or {}).get("body") or ""
    try:
        return base64.b64decode(b + "=" * (-len(b) % 4))
    except Exception:
        return b""


q = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": W, "limit": 5, "include_msg_body": "true"},
                 timeout=40)
for t in (q.json() or {}).get("transactions") or []:
    for om in (t.get("out_msgs") or []):
        if (om.get("destination") or "").lower() != ROUTER:
            continue
        c = Cell.one_from_boc(raw(om))
        s = c.begin_parse()
        s.load_uint(32); s.load_uint(64); s.load_coins(); s.load_address()
        s.load_bool(); s.load_coins(); s.load_bool()
        sp = s.load_ref().begin_parse()
        print("deadline", sp.load_uint(32))
        print("rcpt", sp.load_address(), "ref", sp.load_address())
        print("fulfill", sp.load_bool(), "reject", sp.load_bool())
        for i, r in enumerate(c.refs[-1].refs):
            print("ref%d bits %d" % (i, r.begin_parse().remaining_bits))
            print("  ", r.to_boc().hex())
        raise SystemExit(0)
