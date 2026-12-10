#!/usr/bin/env python3
import base64, requests
from pytoniq_core import Cell

POOL = "0:da138320265af05ff498336a78354c2f425bebc36ebe4c82c295e3702f4424b9"
VAULT = "0:a62e788fb042f86df044eb1205e0fc7695c227a164b65895b834f1eb29de570b"


def raw(m):
    b = ((m or {}).get("message_content") or {}).get("body") or ""
    try:
        return base64.b64decode(b + "=" * (-len(b) % 4))
    except Exception:
        return b""


q = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": VAULT, "start_utime": 1796909460,
                         "end_utime": 1796909490, "include_msg_body": "true",
                         "limit": 50}, timeout=40)
for t in (q.json() or {}).get("transactions") or []:
    outs = t.get("out_msgs") or []
    if not any((om.get("destination") or "").lower() == POOL for om in outs):
        continue
    print("TX", t.get("hash"))
    c = Cell.one_from_boc(raw(t.get("in_msg")))
    s = c.begin_parse()
    print("op %08x qid %d amount %d" % (s.load_uint(32), s.load_uint(64),
                                        s.load_coins()))
    print("after amount: bits", s.remaining_bits, "refs", s.remaining_refs)
    r0 = s.load_ref().begin_parse()
    print("pool", r0.load_address())
    print("step inner bits", r0.remaining_bits, "refs", r0.remaining_refs)
    r1 = r0.load_ref().begin_parse()
    print("kind_out", r1.load_bool(), "limit", r1.load_coins(),
          "next", r1.load_bool(), "left", r1.remaining_bits,
          "refs", r1.remaining_refs)
    r2 = s.load_ref().begin_parse()
    print("deadline", r2.load_uint(32), "rcpt", r2.load_address(),
          "ref", r2.load_address(), "ful", r2.load_bool(), "rej", r2.load_bool(),
          "left", r2.remaining_bits, "refs", r2.remaining_refs)
    print("outer left", s.remaining_bits, "refs", s.remaining_refs)
    for om in outs:
        if (om.get("destination") or "").lower() != POOL:
            continue
        oc = Cell.one_from_boc(raw(om))
        os_ = oc.begin_parse()
        print(" POOL BODY op %08x bits %d refs %d"
              % (os_.load_uint(32), os_.remaining_bits, os_.remaining_refs))
        print(" ", oc.to_boc().hex())
    break
