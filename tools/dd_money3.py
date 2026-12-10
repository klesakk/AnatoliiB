#!/usr/bin/env python3
import requests

W = "0:6e60c55e7b5460462af977082ccd65eacf169bf3d0ce5d291c0f20983fed71f5"
ROUTER = "0:dae153a74d894bbc32748198cd626e4f5df4a69ad2fa56ce80fc2644b5708d20"
U = "https://toncenter.com/api/v3/transactions"

r = requests.get(U, params={"account": W, "limit": 12, "include_msg_body": "true"},
                 timeout=30)
start = None
for t in (r.json() or {}).get("transactions") or []:
    for om in t.get("out_msgs") or []:
        if ((om.get("destination") or "").lower() == ROUTER
                and int(om.get("value") or 0) > 50_000_000):
            start = om.get("hash")
    if start:
        break
print("start", start)
if not start:
    raise SystemExit("not found")

q = [start]
seen = set()
i = 0
while q and i < 20:
    h = q.pop(0)
    if h in seen:
        continue
    seen.add(h)
    rr = requests.get(U, params={"msg_hash": h, "include_msg_body": "true"},
                      timeout=30)
    for t in (rr.json() or {}).get("transactions") or []:
        im = t.get("in_msg") or {}
        cp = (t.get("description") or {}).get("compute_ph") or {}
        print("TX to", (im.get("destination") or "")[:18], "val", im.get("value"),
              "exit", cp.get("exit_code"), "aborted", t.get("aborted"))
        for om in t.get("out_msgs") or []:
            print("   OUT", (om.get("destination") or "")[:18], om.get("value"))
            if om.get("hash"):
                q.append(om["hash"])
    i += 1
