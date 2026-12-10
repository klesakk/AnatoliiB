p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()

old = '''def _dd_paid(addr: str, t0: int) -> int:'''
assert s.count(old) == 1
s = s.replace(old, '''def _dd_out(addr: str, t0: int) -> int:
    """TON the wallet sent out after t0 (swap value and gas)."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("utime") or 0) < t0:
            continue
        for o in (t.get("out_msgs") or []):
            total += int(o.get("value") or 0)
    return total


def _dd_paid(addr: str, t0: int) -> int:''')

old = '''        filled = _dd_paid(row["address"], t0)
        if filled <= 0 and cur > have + 1_000_000:
            filled = cur - before
        if filled > 0:
            break
    if filled <= 0:
        raise SwapError("TON не пришёл от продажи dedust")'''
assert s.count(old) == 2
s = s.replace(old, '''        _paid = _dd_paid(row["address"], t0)
        if _paid > 0:
            filled = _paid + _dd_excess(row["address"], t0) - _dd_out(row["address"], t0)
            break
    if filled == 0 and cur > before:
        filled = cur - before
    if filled == 0:
        raise SwapError("TON не пришёл от продажи dedust")''')

open(p, "w").write(s)
print("patched")
