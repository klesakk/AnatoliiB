"""Fetch token extras inside the gather, cache them 5 min."""
t = "/opt/pumprdr/tg.py"
s = open(t).read()

a = '''        _r1, _r2 = await asyncio.gather(
            asyncio.wait_for(_ex(), 2.0), _bal(), return_exceptions=True)
        _fh = _FXC.get(mint)
        if _fh and time.time() - _fh[0] < 60:
            _fx = _fh[1]
        else:
            try:
                _fx = await asyncio.wait_for(asyncio.to_thread(TI.fetch, mint), 3.0) or {}
            except Exception:
                _fx = {}
            if len(_FXC) > 400:
                _FXC.clear()
            _FXC[mint] = (time.time(), _fx)'''
assert s.count(a) == 1, s.count(a)
s = s.replace(a, '''        async def _fxg():
            _h = _FXC.get(mint)
            if _h and time.time() - _h[0] < 300:
                return _h[1]
            try:
                _v = await asyncio.wait_for(asyncio.to_thread(TI.fetch, mint), 2.0) or {}
            except Exception:
                _v = {}
            if _v:
                if len(_FXC) > 400:
                    _FXC.clear()
                _FXC[mint] = (time.time(), _v)
            return _v

        _r1, _r2, _r3 = await asyncio.gather(
            asyncio.wait_for(_ex(), 1.5), _bal(), _fxg(), return_exceptions=True)
        _fx = _r3 if isinstance(_r3, dict) else ((_FXC.get(mint) or (0, {}))[1])''')

open(t, "w").write(s)
print("patched")
