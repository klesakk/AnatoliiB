p = "/opt/pumprdr/tg.py"
s = open(p).read()
old = '''        _r1, _r2, _r3 = await asyncio.gather(
            asyncio.wait_for(_ex(), 2.0), _bal(),
            asyncio.to_thread(Pos.current_price_ton, pos), return_exceptions=True)'''
assert s.count(old) == 1
s = s.replace(old, '''        _r1, _r2 = await asyncio.gather(
            asyncio.wait_for(_ex(), 2.0), _bal(), return_exceptions=True)''')
old = '''        try:
            _pt1 = float(_r3)
        except Exception:
            _pt1 = 0.0'''
assert s.count(old) == 1
s = s.replace(old, '''        _pt1 = 0.0''')
open(p, "w").write(s)
print("patched")
