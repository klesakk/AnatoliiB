import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
a = 'params={"account": r, "limit": 8, "include_msg_body": "true"},\n'
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, 'params={"account": r, "limit": 25, "include_msg_body": "true"},\n', 1)
b = '''                    if op in (DEX_BUY, DEX_SELL, CURVE_BUY, CURVE_SELL):
                        ops.add(op)
            break
'''
assert s.count(b) == 1, ("b", s.count(b))
s = s.replace(b, '''                    if op in (DEX_BUY, DEX_SELL, CURVE_BUY, CURVE_SELL):
                        ops.add(op)
                if len(ops) >= 2:
                    break
            break
''', 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "tg.py"
s2 = io.open(p2, encoding="utf-8").read()
c = '''    out = {"mint": mint, "uid": uid,
'''
assert s2.count(c) == 1, ("c", s2.count(c))
d = '''    _pxt = float(_pv or _pt0 or ((px / usd) if (usd and px) else 0.0) or 0.0)
    if _pxt <= 0 and ohlc:
        try:
            _pxt = float(ohlc[-1].get("c") or 0)
        except Exception:
            _pxt = 0.0
    out = {"mint": mint, "uid": uid,
'''
s2 = s2.replace(c, d, 1)
e = '           "px_ton": float(_pv or _pt0 or ((px / usd) if (usd and px) else 0.0) or 0),\n'
assert s2.count(e) == 1, ("e", s2.count(e))
s2 = s2.replace(e, '           "px_ton": _pxt,\n', 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
