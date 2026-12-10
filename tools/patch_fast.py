p = "/opt/pumprdr/tg.py"
s = open(p).read()

old = '''    if (TT._CURVE_C.get(mint) or (0, False))[1]:
        ex = (_EXC.get(mint) or (0, {}))[1] or {}
    else:
        try:
            ex = await asyncio.wait_for(_ex(), 2.0)
        except Exception:
            ex = (_EXC.get(mint) or (0, {}))[1] or {}'''
assert s.count(old) == 1
s = s.replace(old, '''    _bl = 0.0
    _pt1 = 0.0
    if (TT._CURVE_C.get(mint) or (0, False))[1]:
        ex = (_EXC.get(mint) or (0, {}))[1] or {}
    else:
        _r1, _r2, _r3 = await asyncio.gather(
            asyncio.wait_for(_ex(), 2.0), _bal(),
            asyncio.to_thread(Pos.current_price_ton, pos), return_exceptions=True)
        ex = _r1 if isinstance(_r1, dict) else ((_EXC.get(mint) or (0, {}))[1] or {})
        try:
            _bl = float(_r2)
        except Exception:
            _bl = 0.0
        try:
            _pt1 = float(_r3)
        except Exception:
            _pt1 = 0.0''')

old = '''    _pv = 0.0
    try:
        _pv = float(await asyncio.to_thread(Pos.current_price_ton, pos) or 0)
    except Exception:
        _pv = 0.0'''
assert s.count(old) == 1
s = s.replace(old, '''    _pv = _pt1
    if _pv <= 0:
        try:
            _pv = float(await asyncio.to_thread(Pos.current_price_ton, pos) or 0)
        except Exception:
            _pv = 0.0''')

old = '''    bal = 0.0
    dec ='''
assert s.count(old) == 1
s = s.replace(old, '''    bal = _bl
    dec =''')

for a, b in (('asyncio.to_thread(CH.resolve, mint, "ton"), 4.0)', 'asyncio.to_thread(CH.resolve, mint, "ton"), 2.5)'),
             ('asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 4.5)', 'asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 3.0)'),
             ('asyncio.to_thread(CH.candles, pool, _alt, 90, "ton"), 2.5)', 'asyncio.to_thread(CH.candles, pool, _alt, 90, "ton"), 2.0)'),
             ('asyncio.to_thread(CH._dex_candles, pool, tf, 90), 3.0)', 'asyncio.to_thread(CH._dex_candles, pool, tf, 90), 2.0)')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)

open(p, "w").write(s)
print("patched")
