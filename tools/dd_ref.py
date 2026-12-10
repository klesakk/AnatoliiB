#!/usr/bin/env python3
"""Recent in-bodies on the DeDust native vault: op, exit code, raw hex."""
import base64, requests
import services.ton as ton
import services.ton_trading as TT

VAULT = ton.raw(TT.DEDUST_VAULT_TON)


def hexb(m):
    b = ((m.get("message_content") or {}).get("body") or "")
    try:
        return base64.b64decode(b + "=" * (-len(b) % 4)).hex()
    except Exception:
        return ""


r = requests.get("https://toncenter.com/api/v3/transactions",
                 params={"account": VAULT, "limit": 80, "include_msg_body": "true"},
                 timeout=30)
txs = (r.json() or {}).get("transactions") or []
print("txs:", len(txs))
ok = 0
for t in txs:
    im = t.get("in_msg") or {}
    b = hexb(im)
    if not b:
        continue
    ex = (t.get("compute_phase") or {}).get("exit_code")
    print("\nnow:", t.get("now"), "| exit:", ex, "| len:", len(b) // 2)
    print("  body:", b[:260])
    for m in (t.get("out_msgs") or [])[:2]:
        print("  out ->", ((m.get("destination") or {}) if isinstance(m.get("destination"), dict)
                          else {}).get("address"), "| outbody:", hexb(m)[:120])
    if ex == 0:
        ok += 1
        if ok >= 3:
            break
