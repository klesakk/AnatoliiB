"""Last wallet transactions with compute exit codes."""
import time
import services.ton as ton

W = "EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp"

r = ton._get("/v2/blockchain/accounts/%s/transactions" % ton.raw(W), {"limit": 6}) or {}
for t in r.get("transactions") or []:
    ts = int(t.get("utime") or 0)
    cp = t.get("compute_phase") or {}
    im = t.get("in_msg") or {}
    print(time.strftime("%d.%m %H:%M:%S", time.gmtime(ts + 10800)),
          "op", (im.get("op_code") or "-").strip(),
          "to", ((im.get("destination") or {}).get("address") or "-")[:14],
          "value %.4f" % (int(im.get("value") or 0) / 1e9),
          "success", t.get("success"),
          "exit", cp.get("exit_code"), cp.get("description"))
    for o in (t.get("out_msgs") or []):
        print("    out", ((o.get("destination") or {}).get("address") or "?")[:14],
              "%.4f" % (int(o.get("value") or 0) / 1e9),
              "op", (o.get("op_code") or "-").strip(),
              "exit", (o.get("compute_phase") or {}).get("exit_code"))
