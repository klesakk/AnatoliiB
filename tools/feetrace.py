"""Per-transaction TON flow for the test wallet: where the money goes."""
import time
import services.ton as ton

W = "EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp"

r = ton._get("/v2/blockchain/accounts/%s/transactions" % ton.raw(W), {"limit": 25}) or {}
txs = r.get("transactions") or []
print("txs", len(txs))
out_sum = in_sum = 0
for t in txs:
    ts = int(t.get("utime") or 0)
    when = time.strftime("%d.%m %H:%M:%S", time.gmtime(ts + 10800))
    im = t.get("in_msg") or {}
    vin = int(im.get("value") or 0)
    op = (im.get("op_code") or "").strip() or "-"
    dst = ((im.get("source") or {}).get("address") or "")
    osum = 0
    outs = []
    for o in (t.get("out_msgs") or []):
        v = int(o.get("value") or 0)
        osum += v
        outs.append("%s %.4f" % (((o.get("destination") or {}).get("address") or "?")[:12], v / 1e9))
    out_sum += osum
    in_sum += vin
    print("%s ok=%s op=%s in=%.4f out=%.4f from=%s %s"
          % (when, t.get("success"), op, vin / 1e9, osum / 1e9, dst[:12], "; ".join(outs)))
print("----")
print("итого пришло %.4f, ушло %.4f, нетто %.4f TON" % (in_sum / 1e9, out_sum / 1e9, (in_sum - out_sum) / 1e9))
