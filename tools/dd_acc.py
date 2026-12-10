#!/usr/bin/env python3
import requests

A = "EQA0GIj1YIwcp0VjyJkncmssKI72XrJC__lNrNACiR-cuU9D"
r = requests.get("https://tonapi.io/v2/blockchain/accounts/%s" % A, timeout=20)
print("status", r.status_code)
j = r.json() if r.status_code == 200 else {}
for k in ("status", "interfaces", "balance", "code_hash", "last_transaction_lt"):
    print(k, j.get(k))
