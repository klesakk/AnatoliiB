#!/usr/bin/env python3
import base64, requests
from pytoniq_core import Cell

POOL = "0:da138320265af05ff498336a78354c2f425bebc36ebe4c82c295e3702f4424b9"
ROUTER = "0:dae153a74d894bbc32748198cd626e4f5df4a69ad2fa56ce80fc2644b5708d20"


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


def txs(acc, lo, hi):
    q = requests.get("https://toncenter.com/api/v3/transactions",
                     params={"account": acc, "start_utime": lo, "end_utime": hi,
                             "include_msg_body": "true", "limit": 100}, timeout=40)
    return (q.json() or {}).get("transactions") or []


p = requests.get("https://tonapi.io/v2/blockchain/accounts/%s/transactions"
                 % POOL, params={"limit": 30}, timeout=40)
cands = [t for t in ((p.json() or {}).get("transactions") or [])
         if ((t.get("in_msg") or {}).get("source") or {}).get("address") == ROUTER
         and t.get("success")]
print("pool cands", len(cands))
t = cands[0].get("now") or cands[0].get("utime")
print("utime", t)

for rt in txs(ROUTER, int(t) - 20, int(t) + 5):
    if not any((om.get("destination") or "").lower() == POOL
               for om in (rt.get("out_msgs") or [])):
        continue
    im = rt.get("in_msg") or {}
    vault = (im.get("source") or "")
    print()
    print("ROUTER TX from", vault, "op", op(raw(im)))
    print("ROUTER IN", raw(im).hex())
    for vt in txs(vault, int(t) - 45, int(t) - 10):
        if not any((om.get("destination") or "").lower() == ROUTER
                   for om in (vt.get("out_msgs") or [])):
            continue
        vim = vt.get("in_msg") or {}
        print("VAULT TX from", vim.get("source"), "val", vim.get("value"),
              "op", op(raw(vim)))
        print("VAULT IN", raw(vim).hex())
        break
    break
