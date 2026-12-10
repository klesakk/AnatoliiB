#!/usr/bin/env python3
import base64, json, requests

H = "tO0_4oqHAkdNJWcKDp9rcjZoV79Sq-yz5i5RaR7muuQ"
h = base64.urlsafe_b64decode(H + "=" * (-len(H) % 4)).hex()
print("hex", h)
for key in ("hash", "msg_hash"):
    r = requests.get("https://toncenter.com/api/v3/transactions",
                     params={key: h, "include_msg_body": "true"}, timeout=30)
    j = r.json() if r.status_code == 200 else {}
    print(key, r.status_code, "n", len((j or {}).get("transactions") or []))
    if r.status_code != 200:
        print("  ", r.text[:200])
