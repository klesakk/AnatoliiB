#!/usr/bin/env python3
import base64, requests

POOL = "0:da138320265af05ff498336a78354c2f425bebc36ebe4c82c295e3702f4424b9"
VAULT = "0:a62e788fb042f86df044eb1205e0fc7695c227a164b65895b834f1eb29de570b"


def d(b):
    try:
        return base64.b64decode(b + "=" * (-len(b) % 4)).hex()
    except Exception:
        return ""


def bh(m):
    return d(((m or {}).get("message_content") or {}).get("body") or "")


r = requests.get("https://tonapi.io/v2/blockchain/accounts/%s/transactions"
                 % POOL, params={"limit": 40}, timeout=40)
txs = (r.json() or {}).get("transactions") or []
pick = [t for t in txs
        if ((t.get("in_msg") or {}).get("source") or {}).get("address") == VAULT
        and t.get("success")]
print("candidates", len(pick))
now = pick[0].get("now") or pick[0].get("utime")
print("utime", now)

q = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": VAULT, "start_utime": int(now) - 30,
                         "end_utime": int(now) + 30,
                         "include_msg_body": "true", "limit": 100}, timeout=40)
print("status", q.status_code)
if q.status_code != 200:
    print(q.text[:300])
    raise SystemExit(1)

found = 0
for t in (q.json() or {}).get("transactions") or []:
    if not any((om.get("destination") or "") == POOL
               for om in (t.get("out_msgs") or [])):
        continue
    found += 1
    im = t.get("in_msg") or {}
    print()
    print("TX", t.get("hash"), "from", im.get("source"))
    print("RAW ", bh(im))
    print("bits", len(bh(im)) * 4)
    for om in (t.get("out_msgs") or []):
        print(" OUT ->", om.get("destination"), "op", bh(om)[:8])
print("found", found)
