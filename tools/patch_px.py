import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''    meta, usd, ex = await asyncio.gather(_meta(), _usd(), _ex())
    px = float(ex.get("price") or 0)'''
assert s.count(old) == 1, "px"
s = s.replace(old, '''    meta, usd, ex, _p0 = await asyncio.gather(_meta(), _usd(), _ex(), _px())
    px = float(_p0 or ex.get("price") or 0)''')
P.write_text(s, encoding="utf-8")
print("patched px")
