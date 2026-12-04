import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    meta, usd, ex, _p0 = await asyncio.gather(_meta(), _usd(), _ex(), _px())
    px = float(_p0 or ex.get("price") or 0)'''
assert s.count(old) == 1, "px"
s = s.replace(old, '''    meta, usd, ex = await asyncio.gather(_meta(), _usd(), _ex())
    px = float(ex.get("price") or 0)''')

old = '''    async def _ex():
        try:
            return await asyncio.to_thread(TI.extra, mint)
        except Exception:
            return {}'''
assert s.count(old) == 1, "ex"
s = s.replace(old, '''    async def _ex():
        hit = _EXC.get(mint)
        if hit and time.time() - hit[0] < 45:
            return hit[1]
        try:
            v = await asyncio.to_thread(TI.extra, mint)
        except Exception:
            v = {}
        _EXC[mint] = (time.time(), v)
        return v''')

old = '''async def pos_metrics(uid: int, pid: int, tf: str = "15"):'''
assert s.count(old) == 1, "anchor"
s = s.replace(old, '''_EXC: dict = {}


async def pos_metrics(uid: int, pid: int, tf: str = "15"):''')
P.write_text(s, encoding="utf-8")
print("patched fast")
