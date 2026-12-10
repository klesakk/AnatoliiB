#!/usr/bin/env python3
import base64, time, requests
from pytoniq_core import Cell

POOL = "0:da138320265af05ff498336a78354c2f425bebc36ebe4c82c295e3702f4424b9"
VAULT = "0:a62e788fb042f86df044eb1205e0fc7695c227a164b65895b834f1eb29de570b"


def raw(m):
    b = ((m or {}).get("message_content") or {}).get("body") or ""
    try:
        return base64.b64decode(b + "=" * (-len(b) % 4))
    except Exception:
        return b""


n = 0
for off in range(0, 600, 100):
    q = requests.get("https://toncenter.com/api/v3/transactions",
                     params={"account": VAULT, "limit": 100, "offset": off,
                             "include_msg_body": "true"}, timeout=40)
    if q.status_code != 200:
        print("status", q.status_code)
        break
    txs = (q.json() or {}).get("transactions") or []
    if not txs:
        break
    for t in txs:
        if not any((om.get("destination") or "").lower() == POOL
                   for om in (t.get("out_msgs") or [])):
            continue
        im = t.get("in_msg") or {}
        b = raw(im)
        try:
            c = Cell.one_from_boc(b)
            s = c.begin_parse()
            op = "%08x" % s.load_uint(32)
            bits = s.remaining_bits
        except Exception:
            op, bits = "?", -1
        n += 1
        print(t.get("now"), "from", (im.get("source") or "")[:14],
              "val", im.get("value"), "op", op, "bits", bits)
    time.sleep(0.6)
print("total", n)
