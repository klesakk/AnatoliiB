#!/usr/bin/env python3
import requests
from pytoniq_core import Address

M = "EQAmbbXQG6ECkRX2YmJwi8AzubLS9Sp-V6EUUNhNVEdWc2i-"
a = Address(M)
mr = "%d:%s" % (a.wc, a.hash_part.hex()).lower()
r = requests.get("https://api.dedust.io/v2/pools", timeout=30)
j = r.json() if r.status_code == 200 else []
print("sample asset", (j[0].get("assets") or [{}])[0])
hit = 0
for p in j:
    addrs = [str((x or {}).get("address") or "").lower() for x in (p.get("assets") or [])]
    if any(mr in x or M.lower() in x for x in addrs):
        hit += 1
        print("pool", p.get("address"), addrs,
              "reserves", [x.get("reserves") for x in (p.get("assets") or [])])
print("hits", hit)
