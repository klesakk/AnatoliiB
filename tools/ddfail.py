"""Detect rejected swaps; raise gas back; no fake -100%."""
p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()

a = "DD_GAS = 85_000_000\nDD_SELL_GAS = 75_000_000\nDD_FWD = 65_000_000"
assert s.count(a) == 1, ("gas", s.count(a))
s = s.replace(a, "DD_GAS = 85_000_000\nDD_SELL_GAS = 110_000_000\nDD_FWD = 75_000_000")

a = "def _dd_paid(addr: str, t0: int) -> int:"
assert s.count(a) == 1, ("paid", s.count(a))
s = s.replace(a, '''def _dd_refund(addr: str, t0: int) -> int:
    """TON refunded with op 0xffffffff after t0 (rejected swap)."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("utime") or 0) < t0:
            continue
        im = t.get("in_msg") or {}
        if (im.get("op_code") or "").strip().lower() == "0xffffffff":
            total += int(im.get("value") or 0)
    return total


def _dd_paid(addr: str, t0: int) -> int:''')

a = '''    if filled == 0 and cur > before:
        filled = cur - before'''
assert s.count(a) == 2, ("delta", s.count(a))
s = s.replace(a, '''    if filled == 0 and _dd_refund(row["address"], t0) > 0:
        raise SwapError("dedust: своп отклонён, газ вернулся")
    if filled == 0 and cur > before:
        filled = cur - before''')
open(p, "w").write(s)
print("trading ok")

t = "/opt/pumprdr/tg.py"
s = open(t).read()

a = '''    if _pv <= 0 and ex.get("price") and usd:
        _pv = float(ex.get("price")) / usd'''
assert s.count(a) == 1, ("px", s.count(a))
s = s.replace(a, '''    if _pv <= 0 and ex.get("price") and usd:
        _pv = float(ex.get("price")) / usd
    if _pv <= 0 and _e_ton0 > 0:
        _pv = _e_ton0''')
open(t, "w").write(s)
print("tg ok")
