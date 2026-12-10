#!/usr/bin/env python3
import base64, requests

POOL = "0:da138320265af05ff498336a78354c2f425bebc36ebe4c82c295e3702f4424b9"
VAULT = "0:a62e788fb042f86df044eb1205e0fc7695c227a164b65895b834f1eb29de570b"


def d(b):
    try:
        return base64.b64decode(b + "=" * (-len(b) % 4)).hex()
    except Exception:
        return ""


r = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": VAULT, "limit": 10,
                         "include_msg_body": "true"}, timeout=40)
print("status", r.status_code)
j = r.json() or {}
print("keys", list(j.keys()))
txs = j.get("transactions") or []
print("txs", len(txs))
for t in txs:
    im = t.get("in_msg") or {}
    print("utime", t.get("now"), "in", d((im.get("message_content") or {}).get("body") or "")[:8],
          "outs", [(om.get("destination") or "")[:12] for om in (t.get("out_msgs") or [])])
