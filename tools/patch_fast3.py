import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    async def _meta():
        try:
            return await asyncio.to_thread(TT.token_meta, mint)
        except Exception:
            return {}'''
assert s.count(old) == 1, "meta"
s = s.replace(old, '''    async def _meta():
        hit = _METAC.get(mint)
        if hit and time.time() - hit[0] < 90:
            return hit[1]
        try:
            v = await asyncio.to_thread(TT.token_meta, mint)
        except Exception:
            v = {}
        _METAC[mint] = (time.time(), v)
        return v''')

old = '''    async def _usd():
        try:
            return float(await asyncio.to_thread(ton.price_usd))
        except Exception:
            return 0.0'''
assert s.count(old) == 1, "usd"
s = s.replace(old, '''    async def _usd():
        if _USDC["t"] and time.time() - _USDC["t"] < 30:
            return _USDC["v"]
        try:
            v = float(await asyncio.to_thread(ton.price_usd))
        except Exception:
            v = 0.0
        if v > 0:
            _USDC["v"], _USDC["t"] = v, time.time()
        return v''')

old = '''_EXC: dict = {}'''
assert s.count(old) == 1, "anchor"
s = s.replace(old, '''_EXC: dict = {}
_METAC: dict = {}
_USDC = {"v": 0.0, "t": 0.0}''')
P.write_text(s, encoding="utf-8")
print("fast3 ok")
