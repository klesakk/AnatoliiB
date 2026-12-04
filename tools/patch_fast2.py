import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''            data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
            if len(data) < 20:
                def _smp0():
                    _c0 = _conn()
                    try:
                        return Pos.candles_from_samples(_c0, mint, int(tf))
                    finally:
                        _c0.close()
                _s0 = await asyncio.to_thread(_smp0)
                if len(_s0) > len(data):
                    data = _s0'''
assert s.count(old) == 1, "metrics order"
s = s.replace(old, '''            def _smp0():
                _c0 = _conn()
                try:
                    return Pos.candles_from_samples(_c0, mint, int(tf))
                finally:
                    _c0.close()
            _s0 = await asyncio.to_thread(_smp0)
            if len(_s0) >= 20:
                data = _s0
            else:
                data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
                if len(_s0) > len(data):
                    data = _s0''')
P.write_text(s, encoding="utf-8")
print("fast2 ok")
