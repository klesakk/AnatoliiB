p = "/opt/pumprdr/tg.py"
s = open(p).read()
old = '''            if len(data) < 12 and pool:
                try:
                    _d3 = await asyncio.wait_for(
                        asyncio.to_thread(CH._dex_candles, pool, tf, 90), 2.0)
                except Exception:
                    _d3 = []
                if len(_d3) > len(data):
                    data = _d3'''
assert s.count(old) == 1
s = s.replace(old, '''            if len(data) < 12 and pool:
                try:
                    _d3 = await asyncio.wait_for(
                        asyncio.to_thread(CH._dex_candles, pool, tf, 90), 2.0)
                except Exception:
                    _d3 = []
                if len(_d3) > len(data):
                    data = _d3
            if len(data) < 12:
                _p2 = ""
                try:
                    _p2 = await asyncio.wait_for(
                        asyncio.to_thread(CH.resolve, mint, "ton"), 2.5)
                except Exception:
                    _p2 = ""
                if _p2 and _p2 != pool:
                    try:
                        _d4 = await asyncio.wait_for(
                            asyncio.to_thread(CH.candles, _p2, tf, 90, "ton"), 3.0)
                    except Exception:
                        _d4 = []
                    if len(_d4) > len(data):
                        data = _d4''')
open(p, "w").write(s)
print("tg patched")
