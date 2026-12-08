"""Read-only probe for master-curve tokens: account type, buy bodies, gas hypothesis.

Run: PYTHONPATH=. ./.venv/bin/python tools/probe_dex.py <mint>
"""
import base64
import sys

import requests
from pytoniq_core import Cell

m = sys.argv[1]
a = requests.get("https://tonapi.io/v2/accounts/" + m, timeout=10)
aj = a.json() or {}
print("account", a.status_code, aj.get("interfaces"), aj.get("get_methods"))
r = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": m, "limit": 100, "include_msg_body": "true"}, timeout=20)
print("toncenter", r.status_code)
ops, nb, ns = {}, 0, 0
for tx in (r.json() or {}).get("transactions") or []:
    im = tx.get("in_msg") or {}
    op = im.get("opcode")
    ops[op] = ops.get(op, 0) + 1
    body = (im.get("message_content") or {}).get("body") or ""
    val = int(im.get("value") or 0)
    jout, outs = 0, []
    for om in tx.get("out_msgs") or []:
        d = (om.get("message_content") or {}).get("decoded") or {}
        am = d.get("amount")
        if d.get("@type") == "jetton_internal_transfer" and not jout:
            jout = int(am.get("value") or 0) if isinstance(am, dict) else int(am or 0)
        outs.append((om.get("opcode"), om.get("value")))
    try:
        c = Cell.one_from_boc(base64.b64decode(body))
        hx = "%d bits %s refs=%d" % (len(c.bits), c.bits.tobytes().hex(), len(c.refs))
    except Exception as e:
        hx = "err %s" % e
    if op == "0xaf750d34" and nb < 12:
        nb += 1
        raw = val / jout if jout else 0
        adj = (val - 50_000_000) / jout if jout else 0
        print("BUY", im.get("created_at"), val, jout, "raw=%.4e adj=%.4e" % (raw, adj), hx)
    elif op == "0x68e870fe" and ns < 4:
        ns += 1
        print("SELL", im.get("created_at"), val, im.get("source"), hx, outs)
print("ops", ops)
