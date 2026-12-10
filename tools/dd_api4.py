#!/usr/bin/env python3
import json, requests
from pytoniq_core import Address

M = "EQAmbbXQG6ECkRX2YmJwi8AzubLS9Sp-V6EUUNhNVEdWc2i-"
a = Address(M)
mr = ("%d:%s" % (a.wc, a.hash_part.hex())).lower()


def norm(x: str) -> str:
    x = (x or "").strip()
    if not x:
        return ""
    if ":" in x:
        return x.lower()
    try:
        z = Address(x)
        return ("%d:%s" % (z.wc, z.hash_part.hex())).lower()
    except Exception:
        return x.lower()


r = requests.get("https://api.dedust.io/v2/pools", timeout=30)
j = r.json() if r.status_code == 200 else []
print("pools", len(j))
hit = 0
for p in j:
    addrs = [norm(str((x or {}).get("address") or "")) for x in (p.get("assets") or [])]
    if mr in addrs:
        hit += 1
        print("HIT", p.get("address"), p.get("type"), addrs,
              [(x or {}).get("reserves") for x in (p.get("assets") or [])])
print("hits", hit)
