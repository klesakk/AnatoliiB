"""Instant tf switch, faster list, cached token fetch, 2-point line."""
c = "/opt/pumprdr/services/chart.py"
s = open(c).read()

a = "        if len(vals) > 2:"
assert s.count(a) == 1, ("png", s.count(a))
s = s.replace(a, "        if len(vals) >= 2:")

a = '''    if net == "ton":
        _g0 = _gt_ohlcv(pool, tf, limit)'''
assert s.count(a) == 1, ("cnd", s.count(a))
s = s.replace(a, '''    if net == "ton" and not fresh:
        _df, _daf = _disk_get(net, pool, tf)
        if _df and len(_df) >= 12:
            _CACHE[key] = (time.time(), _df)
            if _daf > 45:
                threading.Thread(target=_bg_refresh, args=(pool, tf, limit, net),
                                 daemon=True).start()
            return _df
    if net == "ton":
        _g0 = _gt_ohlcv(pool, tf, limit)''')
open(c, "w").write(s)
print("chart ok")

t = "/opt/pumprdr/tg.py"
s = open(t).read()

a = '''            hit = _PNLC.get(p["id"])
            if hit and time.time() - hit[0] < 45:'''
assert s.count(a) == 1, ("ttl", s.count(a))
s = s.replace(a, '''            hit = _PNLC.get(p["id"])
            if hit and time.time() - hit[0] < 180:''')

a = "        with ThreadPoolExecutor(6) as ex:"
assert s.count(a) == 1, ("pool", s.count(a))
s = s.replace(a, "        with ThreadPoolExecutor(8) as ex:")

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
