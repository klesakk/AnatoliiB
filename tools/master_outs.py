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
            full = (mt or {}).get("hash")
            ft = ton._get("/v2/blockchain/transactions/%s" % full) or mt or {}
            outs = ft.get("out_msgs") or []
            print("ASK", int(m.get("value") or 0), "master outs:", len(outs),
                  "fees", ft.get("total_fees"), "ph", ft.get("compute_ph"))
            for mo in outs:
                print("   ->", int(mo.get("value") or 0),
                      (mo.get("destination") or {}).get("address"), "op", mo.get("op_code"))
        print("-" * 40)
