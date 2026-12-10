p = "services/ton_trading.py"
s = open(p).read()

old = '''def _dd_params():'''
assert s.count(old) == 1
s = s.replace(old, '''def _dd_paid(addr: str, t0: int) -> int:
    """TON actually paid out by a swap after t0 (payout ops only)."""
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
        if im.get("op_code") in (0xD53276DB, 0xFFFFFFFF, None):
            continue
        total += int(im.get("value") or 0)
    return total


def _dd_params():''')

old = '''        filled = cur - before - _dd_excess(row["address"], t0)
        if filled > 0:
            break'''
assert s.count(old) == 2, s.count(old)
s = s.replace(old, '''        filled = _dd_paid(row["address"], t0)
        if filled <= 0 and cur > have + 1_000_000:
            filled = cur - before
        if filled > 0:
            break''')
open(p, "w").write(s)
print("patched")
