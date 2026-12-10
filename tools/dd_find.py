#!/usr/bin/env python3
import requests

r = requests.get("https://api.dexscreener.com/latest/dex/search",
                 params={"q": "TON"}, timeout=20)
seen = {}
for p in (r.json() or {}).get("pairs") or []:
    if (p.get("dexId") or "") != "dedust":
        continue
    b = (p.get("baseToken") or {}).get("address") or ""
    q = (p.get("quoteToken") or {}).get("address") or ""
    if not b or not q or b in seen:
        continue
    seen[b] = (p.get("pairAddress"), (p.get("liquidity") or {}).get("usd") or 0)
for k, v in list(seen.items())[:8]:
    print(k, v)
print("total", len(seen))
