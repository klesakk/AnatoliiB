#!/usr/bin/env python3
import base64, requests

H = "tO0_4oqHAkdNJWcKDp9rcjZoV79Sq-yz5i5RaR7muuQ"
U = "https://toncenter.com/api/v3/transactions"


def hx(b64):
    return base64.urlsafe_b64decode(b64 + "=" * (-len(b64) % 4)).hex()


q = [hx(H)]
seen = set()
i = 0
while q and i < 25:
    h = q.pop(0)
    if h in seen:
        continue
    seen.add(h)
    r = requests.get(U, params={"hash": h, "include_msg_body": "true"}, timeout=30)
    if r.status_code != 200:
        print("status", r.status_code, h[:12])
        continue
    for t in (r.json() or {}).get("transactions") or []:
        im = t.get("in_msg") or {}
        print("TX to", (im.get("destination") or "")[:16], "val", im.get("value"),
              "exit", ((t.get("description") or {}).get("compute_ph") or {}).get("exit_code"),
              "aborted", t.get("aborted"))
        for om in t.get("out_msgs") or []:
            print("   OUT", (om.get("destination") or "")[:16], om.get("value"))
            if om.get("hash"):
                q.append(om["hash"])
    i += 1
