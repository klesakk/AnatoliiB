#!/usr/bin/env python3
"""Find successful dedust_swap bodies and their out msgs."""
import base64, json, time, requests
import services.ton as ton
import services.ton_trading as TT

VAULT = ton.raw(TT.DEDUST_VAULT_TON)
URL = "https://tonapi.io/v2/blockchain/accounts/%s/transactions" % VAULT


def d(b):
    try:
        return base64.b64decode(b + "=" * (-len(b) % 4)).hex()
    except Exception:
        return ""


found = []
before = None
for page in range(15):
    p = {"limit": 100}
    if before:
        p["before_lt"] = before
    r = requests.get(URL, params=p, timeout=40)
    if r.status_code != 200:
        print("status", r.status_code)
        break
    txs = (r.json() or {}).get("transactions") or []
    if not txs:
        break
    before = txs[-1].get("lt")
    for t in txs:
        im = t.get("in_msg") or {}
        if (im.get("decoded_op_name") == "dedust_swap"
                and t.get("success") and (t.get("compute_phase") or {}).get("exit_code") == 0):
            found.append((t, im))
    print("page", page, "found", len(found))
    if len(found) >= 2:
        break
    time.sleep(1)

for t, im in found[:2]:
    print()
    print("TX", t.get("hash"), "value", im.get("value"), "src", (im.get("source") or {}).get("address"))
    print("RAW ", d(im.get("raw_body") or ""))
    print("JSON", json.dumps(im.get("decoded_body"), ensure_ascii=False))
    for i, om in enumerate(t.get("out_msgs") or []):
        print("OUT%d -> %s val=%s op=%s" % (i,
              (om.get("destination") or {}).get("address"), om.get("value"),
              om.get("decoded_op_name")))
        print("     ", json.dumps(om.get("decoded_body"), ensure_ascii=False)[:300])
print("total", len(found))
