#!/usr/bin/env python3
import json, requests
from pytoniq_core import Address

M = "EQAmbbXQG6ECkRX2YmJwi8AzubLS9Sp-V6EUUNhNVEdWc2i-"
a = Address(M)
mr = ("%d:%s" % (a.wc, a.hash_part.hex())).lower()
r = requests.get("https://api.dedust.io/v2/pools", timeout=30)
j = r.json() if r.status_code == 200 else []
print("pools", len(j))
print("sample", json.dumps(j[0])[:400])
hit = 0
for p in j:
    addrs = [str((x or {}).get("address") or "").lower() for x in (p.get("assets") or [])]
    if any(mr == x or mr in x for x in addrs):
        hit += 1
        print("HIT", p.get("address"), addrs,
              [x.get("reserves") for x in (p.get("assets") or [])])
print("hits", hit)
