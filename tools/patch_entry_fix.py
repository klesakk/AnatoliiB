p = "/opt/pumprdr/tg.py"
s = open(p).read()

old = '''           "entry_ton": float((spent / tok) if tok else 0.0),'''
assert s.count(old) == 1
s = s.replace(old, '''           "entry_ton": float(_e_ton0 or ((spent / tok) if tok else 0.0)),''')

old = '''            if not data and spent and tok:'''
assert s.count(old) == 1
s = s.replace(old, '''            if len(data) < 12 and pool:
                try:
                    _d3 = await asyncio.wait_for(
                        asyncio.to_thread(CH._dex_candles, pool, tf, 90), 3.0)
                except Exception:
                    _d3 = []
                if len(_d3) > len(data):
                    data = _d3
            if not data and spent and tok:''')

open(p, "w").write(s)
print("patched")
