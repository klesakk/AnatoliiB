#!/usr/bin/env python3
"""Print reserves, token decimals and dexscreener price for scale calibration."""
import sys, json, requests
import services.ton as ton
import services.ton_trading as TT

MINT = sys.argv[1] if len(sys.argv) > 1 else "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
POOL = sys.argv[2] if len(sys.argv) > 2 else "EQDaE4MgJlrwX_SYM2p4NUwvQlvrw26-TILCleNwL0QkuS33"

meta = TT.token_meta(MINT)
print("decimals:", meta.get("decimals"), "symbol:", meta.get("symbol"))
print("reserves:", TT._nums(TT.run_get_args(POOL, "get_reserves", [])))
try:
    r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % MINT, timeout=10)
    for x in (r.json() or {}).get("pairs") or []:
        if (x.get("pairAddress") or "") != POOL:
            continue
        print("priceNative:", x.get("priceNative"), "priceUsd:", x.get("priceUsd"))
        print("liq:", (x.get("liquidity") or {}).get("usd"))
except Exception as e:
    print("dexscreener:", repr(e)[:120])
