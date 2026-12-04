import time
import services.ton as ton

W = ton._norm("EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp")
d = ton._get("/v2/blockchain/accounts/%s/transactions" % W, params={"limit": 3})
for t in (d or {}).get("transactions") or []:
    for m in t.get("out_msgs") or []:
        if m.get("op_code") != "0xcc1a97af" or not m.get("hash"):
            continue
        time.sleep(1.2)
        jt = ton._get("/v2/blockchain/messages/%s/transaction" % m["hash"])
        for om in (jt or {}).get("out_msgs") or []:
            if om.get("op_code") != "0xcc1a97b0":
                continue
            time.sleep(1.2)
            mt = ton._get("/v2/blockchain/messages/%s/transaction" % om["hash"])
            for e in (mt or {}).get("out_msgs") or []:
                print("op", e.get("op_code"), "value", e.get("value"))
                print("  body:", (e.get("raw_body") or "")[:400])
                print("  data:", str(e.get("msg_data"))[:600])
