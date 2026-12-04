import time
import services.ton as ton

W = ton._norm("EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp")
ME = "0:6e60c55e7b5460462af977082ccd65eacf169bf3d0ce5d291c0f20983fed71f5"

d = ton._get("/v2/blockchain/accounts/%s/transactions" % W, params={"limit": 3})
for t in (d or {}).get("transactions") or []:
    for m in t.get("out_msgs") or []:
        if m.get("op_code") != "0xcc1a97af" or not m.get("hash"):
            continue
        print("=== ASK value", int(m.get("value") or 0))
        time.sleep(1.2)
        jw_tx = ton._get("/v2/blockchain/messages/%s/transaction" % m["hash"])
        for om in (jw_tx or {}).get("out_msgs") or []:
            print("  jw ->", int(om.get("value") or 0), (om.get("destination") or {}).get("address"),
                  "op", om.get("op_code"))
            if om.get("op_code") != "0xcc1a97b0" or not om.get("hash"):
                continue
            time.sleep(1.2)
            mt = ton._get("/v2/blockchain/messages/%s/transaction" % om["hash"])
            print("   master outs:")
            for mo in (mt or {}).get("out_msgs") or []:
                dst = (mo.get("destination") or {}).get("address")
                print("     ->", int(mo.get("value") or 0), dst, "op", mo.get("op_code"),
                      "к нам" if dst == ME else "")
        print("-" * 50)
