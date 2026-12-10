"""Longer list cache, cached token fetch."""
t = "/opt/pumprdr/tg.py"
s = open(t).read()

a = '''            hit = _PNLC.get(p["id"])
            if hit and time.time() - hit[0] < 30:'''
assert s.count(a) == 1, ("ttl", s.count(a))
s = s.replace(a, '''            hit = _PNLC.get(p["id"])
            if hit and time.time() - hit[0] < 180:''')

a = "            if time.time() - hit[0] >= 30:"
assert s.count(a) == 1, ("stale", s.count(a))
s = s.replace(a, "            if time.time() - hit[0] >= 120:")

a = 'async def pos_metrics(uid: int, pid: int, tf: str = "15"):'
assert s.count(a) == 1, ("def", s.count(a))
s = s.replace(a, '_FXC: dict = {}\n\n\n' + a)

a = '''        try:
            _fx = await asyncio.wait_for(asyncio.to_thread(TI.fetch, mint), 3.0) or {}
        except Exception:
            _fx = {}'''
assert s.count(a) == 1, ("fx", s.count(a))
s = s.replace(a, '''        _fh = _FXC.get(mint)
        if _fh and time.time() - _fh[0] < 60:
            _fx = _fh[1]
        else:
            try:
                _fx = await asyncio.wait_for(asyncio.to_thread(TI.fetch, mint), 3.0) or {}
            except Exception:
                _fx = {}
            if len(_FXC) > 400:
                _FXC.clear()
            _FXC[mint] = (time.time(), _fx)''')
open(t, "w").write(s)
print("tg ok")
