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
        print("op %08x" % s.load_uint(32))
        print("qid", s.load_uint(64))
        print("amount", s.load_coins())
        print("pool", s.load_address())
        print("reserved", s.load_bool())
        print("limit", s.load_coins())
        m = s.load_bool()
        print("maybe_ref", m)
        if m:
            print("  ref extra", s.load_ref().begin_parse().remaining_bits)
        print("left bits", s.remaining_bits, "refs", s.remaining_refs)
        sp = s.load_ref().begin_parse()
        print("deadline", sp.load_uint(32))
        print("rcpt", sp.load_address())
        print("referral", sp.load_address())
        print("fulfill", sp.load_bool(), "reject", sp.load_bool())
        print("sp left", sp.remaining_bits, sp.remaining_refs)
        print("left2", s.remaining_bits, s.remaining_refs)
        raise SystemExit(0)
