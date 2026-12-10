#!/usr/bin/env python3
"""Decode real vault swap bodies via tonapi decoded_body."""
import collections, json, time, requests
import services.ton as ton
import services.ton_trading as TT

VAULT = ton.raw(TT.DEDUST_VAULT_TON)
URL = "https://tonapi.io/v2/blockchain/accounts/%s/transactions" % VAULT


def d(b):
    try:
        import base64
        return base64.b64decode(b + "=" * (-len(b) % 4)).hex()
    except Exception:
        return ""


names = collections.Counter()
samples = []
before = None
for page in range(3):
    p = {"limit": 100}
    if before:
        p["before_lt"] = before
    r = requests.get(URL, params=p, timeout=40)
    if r.status_code != 200:
        print("status", r.status_code, r.text[:200])
        break
    txs = (r.json() or {}).get("transactions") or []
    if not txs:
        break
    before = txs[-1].get("lt")
    for t in txs:
        im = t.get("in_msg") or {}
        h = d(im.get("raw_body") or "")
        names[im.get("decoded_op_name") or h[:8] or "-"] += 1
        if h.startswith("6f979ef5") and len(samples) < 4:
            samples.append((t, im, h))
    if len(samples) >= 4:
        break
    time.sleep(1)

print("names:", names.most_common(10))
for t, im, h in samples:
    print()
    print("TX", t.get("hash"), "success", t.get("success"))
    print("op_name", im.get("decoded_op_name"))
    print("RAW ", h)
    print("JSON", json.dumps(im.get("decoded_body"), ensure_ascii=False))
    for i, om in enumerate(t.get("out_msgs") or []):
        print("OUT%d -> %s val=%s" % (i,
              (om.get("destination") or {}).get("address"), om.get("value")))
        print("     op", om.get("op_code"), om.get("decoded_op_name"))
        print("     ", json.dumps(om.get("decoded_body"), ensure_ascii=False)[:400])
