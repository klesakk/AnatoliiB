p = "/opt/pumprdr/tg.py"
s = open(p).read()

old = '''            elif len(_s0) >= 2:
                data = _s0
            else:'''
assert s.count(old) == 1
s = s.replace(old, '''            elif False:
                data = _s0
            else:''')

old = '''                        asyncio.to_thread(CH.resolve, mint, "ton"), 3.0)'''
assert s.count(old) == 1
s = s.replace(old, '''                        asyncio.to_thread(CH.resolve, mint, "ton"), 4.0)''')

old = '''                        asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 3.0)) if pool else []'''
assert s.count(old) == 1
s = s.replace(old, '''                        asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 4.5)) if pool else []''')

old = '''                if len(_s0) > len(data):
                    data = _s0
                if len(data) < 4 and pool:
                    for _alt in ("1", "5"):'''
assert s.count(old) == 1
s = s.replace(old, '''                if len(data) < 12 and len(_s0) > len(data):
                    data = _s0
                if len(data) < 12 and pool:
                    for _alt in ("5", "15", "1"):''')

old = '''                        if len(_d2) > len(data):
                            data = _d2'''
assert s.count(old) == 1
s = s.replace(old, '''                        if len(_d2) > len(data):
                            data = _d2
                        if len(data) >= 12:
                            break''')

open(p, "w").write(s)
print("patched")
