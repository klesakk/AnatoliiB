p = "services/ton_trading.py"
s = open(p).read()

old = '''def _dd_params():'''
assert s.count(old) == 1
s = s.replace(old, '''def _dd_excess(addr: str, t0: int) -> int:
    """Excess refunds after t0 (they are not sale income)."""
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
        if im.get("op_code") == 0xD53276DB:
            total += int(im.get("value") or 0)
    return total


def _dd_params():''')

old = '''    got = 0
    left = False
    t0 = int(time.time()) - 1
    for _j in range(12):
        time.sleep(0.6 if _j < 6 else 1.2)
        try:
            cur = int(ton.balance(row["address"]) * NANO)
        except Exception:
            continue
        if cur < have - 1_000_000 or cur > have + 1_000_000:
            left = True
            got = cur - before
        if left and got > 0:
            break
    _in = 0
    for _k in range(6):
        _in = _dd_in(row["address"], t0)
        if _in > 0:
            break
        time.sleep(0.8)
    if _in > 0:
        got = _in
    if got <= 0:
        raise SwapError("TON не пришёл от продажи dedust")
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}'''
assert s.count(old) == 2, s.count(old)
s = s.replace(old, '''    filled = 0
    t0 = int(time.time()) - 1
    for _j in range(14):
        time.sleep(0.7 if _j < 7 else 1.2)
        try:
            cur = int(ton.balance(row["address"]) * NANO)
        except Exception:
            continue
        filled = cur - before - _dd_excess(row["address"], t0)
        if filled > 0:
            break
    if filled <= 0:
        raise SwapError("TON не пришёл от продажи dedust")
    return {"hash": h, "wallet": row["address"], "filled": filled,
            "out_raw": filled}''')
open(p, "w").write(s)
print("patched")
