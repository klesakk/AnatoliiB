import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''_MBASE: dict = {}'''
assert s.count(old) == 1, "pool"
s = s.replace(old, '''_MBASE: dict = {}
_POOL: dict = {}''')
old = '''            pool = m["ex"].get("pair") or await asyncio.to_thread(CH.resolve, m["mint"], "ton")
            try:
                data = (await asyncio.wait_for(
                    asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 2.5)) if pool else []
            except Exception:
                data = []
            if len(data) < 20:
                def _smp():
                    _c = _conn()
                    try:
                        return Pos.candles_from_samples(_c, m["mint"], int(tf))
                    finally:
                        _c.close()
                _s = await asyncio.to_thread(_smp)
                if len(_s) > len(data):
                    data = _s'''
assert s.count(old) == 1, "blk"
new = '''            def _smp():
                _c = _conn()
                try:
                    return Pos.candles_from_samples(_c, m["mint"], int(tf))
                finally:
                    _c.close()
            data = await asyncio.to_thread(_smp)
            if len(data) < 20:
                pool = m["ex"].get("pair") or _POOL.get(m["mint"], "")
                if not pool:
                    try:
                        pool = await asyncio.wait_for(
                            asyncio.to_thread(CH.resolve, m["mint"], "ton"), 1.5)
                    except Exception:
                        pool = ""
                    if pool:
                        _POOL[m["mint"]] = pool
                if pool:
                    try:
                        _g = await asyncio.wait_for(
                            asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 1.5)
                    except Exception:
                        _g = []
                    if len(_g) > len(data):
                        data = _g'''
s = s.replace(old, new)
P.write_text(s, encoding="utf-8")
print("ok")
