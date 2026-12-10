#!/usr/bin/env python3
import collections, json, requests

R = "0:dae153a74d894bbc32748198cd626e4f5df4a69ad2fa56ce80fc2644b5708d20"
URL = "https://tonapi.io/v2/blockchain/accounts/%s/transactions" % R

names = collections.Counter()
rows = []
r = requests.get(URL, params={"limit": 100}, timeout=40)
print("status", r.status_code)
if r.status_code != 200:
    print(r.text[:300])
    raise SystemExit(1)
txs = (r.json() or {}).get("transactions") or []
print("txs", len(txs))
for t in txs:
    im = t.get("in_msg") or {}
    names[im.get("decoded_op_name") or im.get("op_code")] += 1
    if len(rows) < 3 and im.get("decoded_body"):
        rows.append(t)
print("ops:", names.most_common(10))
for t in rows:
    im = t.get("in_msg") or {}
    print()
    print("TX", t.get("hash"), "succ", t.get("success"))
    print("from", (im.get("source") or {}).get("address"))
    print("IN ", json.dumps(im.get("decoded_body"), ensure_ascii=False))
    for om in (t.get("out_msgs") or []):
        print("OUT ->", (om.get("destination") or {}).get("address"),
              "op", om.get("op_code"), om.get("decoded_op_name"))
        print("    ", json.dumps(om.get("decoded_body"), ensure_ascii=False)[:500])
