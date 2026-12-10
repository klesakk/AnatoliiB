#!/usr/bin/env python3
import base64, requests
from pytoniq_core import Cell

ROUTER = "0:dae153a74d894bbc32748198cd626e4f5df4a69ad2fa56ce80fc2644b5708d20"
NVAULT = "0:9722b4b6e1388e5c9044b540e50fdbaaa34ed3c1f5b352bbb65c5312f7edb1b9"


def raw(m):
    b = ((m or {}).get("message_content") or {}).get("body") or ""
    try:
        return base64.b64decode(b + "=" * (-len(b) % 4))
    except Exception:
        return b""


def op(b):
    try:
        return "%08x" % Cell.one_from_boc(b).begin_parse().load_uint(32)
    except Exception:
        return "?"


q = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": NVAULT, "start_utime": 1796913100,
                         "end_utime": 1796913300, "include_msg_body": "true",
                         "limit": 100}, timeout=40)
print("status", q.status_code)
n = 0
for t in (q.json() or {}).get("transactions") or []:
    if not any((om.get("destination") or "").lower() == ROUTER
               for om in (t.get("out_msgs") or [])):
        continue
    n += 1
    im = t.get("in_msg") or {}
    print()
    print("TX", t.get("hash"), "from", im.get("source"), "val", im.get("value"),
          "op", op(raw(im)))
    print("IN", raw(im).hex())
    for om in (t.get("out_msgs") or []):
        if (om.get("destination") or "").lower() == ROUTER:
            print("OUT op", op(raw(om)), "bits", len(raw(om)) * 8)
    if n >= 3:
        break
print("n", n)
