#!/usr/bin/env python3
import requests

M = "EQAmbbXQG6ECkRX2YmJwi8AzubLS9Sp-V6EUUNhNVEdWc2i-"
r = requests.get("https://api.dedust.io/v2/pools", timeout=30)
print("status", r.status_code)
j = r.json() if r.status_code == 200 else []
print("pools", len(j) if isinstance(j, list) else type(j))
hit = 0
for p in (j if isinstance(j, list) else []):
    addrs = [str((a or {}).get("address") or "") for a in (p.get("assets") or [])]
    if any(M in a for a in addrs):
        hit += 1
        print("pool", p.get("address"), addrs,
              "reserves", [a.get("reserves") for a in (p.get("assets") or [])],
              "type", p.get("type"))
print("hits", hit)
