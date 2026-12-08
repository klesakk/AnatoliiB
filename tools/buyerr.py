"""Clearer error when no ston.fi route exists; try more pools first.

Run: ./.venv/bin/python tools/buyerr.py
"""
import io

P = "services/ton_trading.py"
s = io.open(P, encoding="utf-8").read()

a = '''    if best:
        return best[1]
    return _sim(offer, ask, units, slip_bps, fee_bps, pools[0] if pools else "")
'''
assert s.count(a) == 1, "tail: %d" % s.count(a)
s = s.replace(a, '''    if best:
        return best[1]
    try:
        return _sim(offer, ask, units, slip_bps, fee_bps, pools[0] if pools else "")
    except SwapError as e:
        t = str(e)
        if "locked" in t or "1999" in t or "1051" in t:
            raise SwapError("токен торгуется на внешнем DEX, маршрута ston.fi нет")
        raise
''')

b = "_sim_best(TON_ASSET, mint, nano, slip, 0, mint, 1 if quick else 4)"
assert s.count(b) == 1, "limit: %d" % s.count(b)
s = s.replace(b, "_sim_best(TON_ASSET, mint, nano, slip, 0, mint, 1 if quick else 8)")

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
