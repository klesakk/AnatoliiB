#!/usr/bin/env python3
import requests

W = "0:6e60c55e7b5460462af977082ccd65eacf169bf3d0ce5d291c0f20983fed71f5"
FIRST = "0:341888f5608c1ca74563c89927726b2c288ef65eb242fff94dacd002891f9cb9"
U = "https://toncenter.com/api/v3/transactions"

r = requests.get(U, params={"account": W, "limit": 12, "include_msg_body": "true"},
                 timeout=30)
start = None
for t in (r.json() or {}).get("transactions") or []:
    for om in t.get("out_msgs") or []:
        if (om.get("destination") or "").lower() == FIRST:
            start = om.get("hash")
    if start:
        break
print("start", start)
q = [start]
seen = set()
i = 0
while q and i < 15:
    h = q.pop(0)
    if not h or h in seen:
        continue
    seen.add(h)
    rr = requests.get(U, params={"msg_hash": h, "include_msg_body": "true"}, timeout=30)
    for t in (rr.json() or {}).get("transactions") or []:
        im = t.get("in_msg") or {}
        cp = (t.get("description") or {}).get("compute_ph") or {}
        print("TX to", (im.get("destination") or "")[:20], "val", im.get("value"),
              "exit", cp.get("exit_code"))
        for om in t.get("out_msgs") or []:
            print("   OUT", (om.get("destination") or "")[:20], om.get("value"))
            q.append(om.get("hash"))
    i += 1
