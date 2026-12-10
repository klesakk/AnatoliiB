#!/usr/bin/env python3
import requests

for name, a in (("factory", "EQBfBWT7X2BHg9tXAxzhz2aKiNTU1tpt5NsiK0uSDW_YAJ67"),
                ("router", "0:DAE153A74D894BBC32748198CD626E4F5DF4A69AD2FA56CE80FC2644B5708D20")):
    r = requests.get("https://tonapi.io/v2/blockchain/accounts/%s/methods" % a,
                     timeout=30)
    print(name, r.status_code)
    if r.status_code == 200:
        print(" ", [m.get("name") or m.get("method_id") for m in (r.json() or {}).get("methods") or []])
    else:
        print(" ", r.text[:200])
