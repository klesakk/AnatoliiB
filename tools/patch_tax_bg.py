import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    meta, usd, ex, _tl = await asyncio.gather(_meta(), _usd(), _ex(), _taxf())
    _tax, _liq_ton = _tl'''
assert s.count(old) == 1, "gather"
s = s.replace(old, '''    meta, usd, ex = await asyncio.gather(_meta(), _usd(), _ex())
    _cv = _CURVE.get(mint)
    _tax, _liq_ton = (_cv[1] if _cv else (0, 0.0))
    asyncio.create_task(_taxf())''')

P.write_text(s, encoding="utf-8")
print("patched tax bg")
