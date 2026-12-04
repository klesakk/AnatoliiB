import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''            else:
                data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
                if len(_s0) > len(data):
                    data = _s0'''
assert s.count(old) == 1, "metrics"
s = s.replace(old, '''            else:
                try:
                    data = (await asyncio.wait_for(
                        asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 2.5)) if pool else []
                except Exception:
                    data = []
                if len(_s0) > len(data):
                    data = _s0''')

old = '''            data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
            if len(data) < 20:'''
assert s.count(old) == 1, "chart"
s = s.replace(old, '''            try:
                data = (await asyncio.wait_for(
                    asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 2.5)) if pool else []
            except Exception:
                data = []
            if len(data) < 20:''')

old = '''        data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
        if len(data) < 20:'''
assert s.count(old) == 1, "warm"
s = s.replace(old, '''        try:
            data = (await asyncio.wait_for(
                asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 2.5)) if pool else []
        except Exception:
            data = []
        if len(data) < 20:''')
P.write_text(s, encoding="utf-8")
print("fast4 ok")
