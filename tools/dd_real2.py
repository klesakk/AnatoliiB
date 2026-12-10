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


def dump(c, ind=""):
    s = c.begin_parse()
    print(ind, "bits", s.remaining_bits, "refs", s.remaining_refs)
    print(ind, c.to_boc().hex())
    for r in c.refs:
        dump(r, ind + "  ")


q = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": VAULT, "start_utime": 1796909460,
                         "end_utime": 1796909490, "include_msg_body": "true",
                         "limit": 50}, timeout=40)
for t in (q.json() or {}).get("transactions") or []:
    outs = t.get("out_msgs") or []
    if not any((om.get("destination") or "").lower() == POOL for om in outs):
        continue
    im = t.get("in_msg") or {}
    print("TX", t.get("hash"), "from", im.get("source"), "val", im.get("value"))
    dump(Cell.one_from_boc(raw(im)))
    for om in outs:
        if (om.get("destination") or "").lower() == POOL:
            print("POOL MSG val", om.get("value"))
            dump(Cell.one_from_boc(raw(om)))
    break
