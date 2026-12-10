p = "services/ton_trading.py"
s = open(p).read()

old = '''def _dd_params():'''
assert s.count(old) == 1
new = '''def _dd_in(addr: str, t0: int) -> int:
    """Incoming TON after t0, excluding excess refunds and bounces."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("now") or 0) < t0:
            continue
        im = t.get("in_msg") or {}
        if not (im.get("source") or {}).get("address"):
            continue
        if im.get("op_code") in (0xD53276DB, 0xFFFFFFFF):
            continue
        total += int(im.get("value") or 0)
    return total


def _dd_params():'''
s = s.replace(old, new)

old = '''    got = 0
    left = False
'''
assert s.count(old) == 2, s.count(old)
s = s.replace(old, '''    got = 0
    left = False
    t0 = int(time.time()) - 1
''')

old = '''    if got <= 0:
        raise SwapError("TON не пришёл от продажи dedust")
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}'''
assert s.count(old) == 2, s.count(old)
s = s.replace(old, '''    _in = _dd_in(row["address"], t0)
    if _in > 0:
        got = _in
    if got <= 0:
        raise SwapError("TON не пришёл от продажи dedust")
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}''')
open(p, "w").write(s)
print("patched")
