#!/usr/bin/env python3
import requests
import services.ton_trading as TT

M = "EQAmbbXQG6ECkRX2YmJwi8AzubLS9Sp-V6EUUNhNVEdWc2i-"
r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % M, timeout=20)
print("status", r.status_code)
for p in (r.json() or {}).get("pairs") or []:
    print(" ", p.get("dexId"), p.get("pairAddress"),
          "quote", (p.get("quoteToken") or {}).get("address"),
          "liq", (p.get("liquidity") or {}).get("usd"))
pool = "EQA0GIj1YIwcp0VjyJkncmssKI72XrJC__lNrNACiR-cuU9D"
print("pool", pool)
try:
    print("reserves", TT._dd_reserves(pool))
except Exception as e:
    print("reserves ERR", type(e).__name__, e)
print("live", TT._dd_live(pool))
print("dedust_pool", TT.dedust_pool(M))
