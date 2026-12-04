import services.ton as ton

W = ton._norm("EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp")

def follow(mh, depth=0):
    if depth > 8:
        return
    t = ton._get("/v2/blockchain/messages/%s/transaction" % mh)
    if not t:
        print("  " * depth, "нет tx для", mh[:12])
        return
    full = t.get("hash")
    ft = ton._get("/v2/blockchain/transactions/%s" % full) or t
    ph = ft.get("compute_ph") or {}
    im = ft.get("in_msg") or {}
    print("  " * depth, ft.get("hash", "")[:16], "exit=", ph.get("exit_code"),
          "ok=", ph.get("success"), "val=", int(im.get("value") or 0),
          "op=", im.get("op_code"), "ph=", sorted(ph.keys()))
    for m in ft.get("out_msgs") or []:
        dst = (m.get("destination") or {}).get("address")
        print("  " * depth, " -> out", int(m.get("value") or 0), "to", dst, "op", m.get("op_code"))
        if m.get("hash"):
            follow(m["hash"], depth + 1)

d = ton._get("/v2/blockchain/accounts/%s/transactions" % W, params={"limit": 3})
for t in (d or {}).get("transactions") or []:
    for m in t.get("out_msgs") or []:
        if m.get("op_code") == "0xcc1a97af" and m.get("hash"):
            print("=== попытка, value", int(m.get("value") or 0))
            follow(m["hash"])
            print("-" * 50)
