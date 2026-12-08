"""Find the pool behind a mint via the router out-messages and dump the buy body.

Run: PYTHONPATH=. ./.venv/bin/python tools/dexmap.py <mint>
"""
import base64
import sys

import requests

from services import ton as T

ROUTER = "EQDAGOcZvdd0mlYwf1ImrbEK53aF9uVjT6lHLxUQZB_2geEG"
H = T._hdr()


def bal(acc: str, mint: str) -> int:
    try:
        r = requests.get("https://tonapi.io/v2/accounts/%s/jettons/%s" % (acc, mint),
                         timeout=8, headers=H)
        if r.status_code == 200:
            return int((r.json() or {}).get("balance") or 0)
    except Exception:
        pass
    return 0


def main() -> None:
    mint = sys.argv[1]
    r = requests.get("https://tonapi.io/v2/blockchain/accounts/%s/transactions" % ROUTER,
                     params={"limit": 200}, timeout=15, headers=H)
    if r.status_code != 200:
        print("router:", r.status_code)
        return
    for tx in (r.json() or {}).get("transactions") or []:
        im = tx.get("in_msg") or {}
        raw = (im.get("raw_body") or "").replace("-", "+").replace("_", "/")
        raw += "=" * (-len(raw) % 4)
        body = base64.b64decode(raw) if raw else b""
        for om in tx.get("out_msgs") or []:
            dst = ((om.get("destination") or {}).get("address")) or ""
            if not dst:
                continue
            if bal(dst, mint) > 0:
                print("POOL", dst)
                print("VALUE", im.get("value"))
                print("BODY", body.hex())
                return
    print("pool not found")


main()
