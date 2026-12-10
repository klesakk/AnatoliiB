"""Warm loop fix, parallel candle sources, always-visible series."""
c = "/opt/pumprdr/services/chart.py"
s = open(c).read()

a = "\"SELECT mint, ex FROM positions WHERE status = 'open'\""
assert s.count(a) == 1, ("sel", s.count(a))
s = s.replace(a, "\"SELECT mint FROM positions WHERE status = 'open'\"")

a = '            p = (json.loads(r["ex"] or "{}") or {}).get("pair") or ""'
assert s.count(a) == 1, ("row", s.count(a))
s = s.replace(a, '            p = ((json.loads(r["ex"] or "{}") or {}).get("pair") or "")'
                 ' if "ex" in r.keys() else ""')

a = "    if len(_rv) >= 2:"
assert s.count(a) == 1, ("thr", s.count(a))
s = s.replace(a, "    if len(_rv) >= 1:")

a = '''        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        if _a > 0:'''
assert s.count(a) == 1, ("line", s.count(a))
s = s.replace(a, '''        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        if _n <= 8:
            _cl = [(xs[_i4], _y(float(_c4["c"]))) for _i4, _c4 in enumerate(_real)]
            if len(_cl) > 1:
                d.line(_cl, fill=acc, width=3, joint="curve")
            elif _cl:
                d.line([(x0, _cl[0][1]), (x1, _cl[0][1])], fill=acc, width=3)
            for _p4 in _cl:
                d.ellipse([_p4[0] - 3, _p4[1] - 3, _p4[0] + 3, _p4[1] + 3], fill=acc)
        if _a > 0:''')
open(c, "w").write(s)
print("chart ok")

t = "/opt/pumprdr/tg.py"
s = open(t).read()

a = "            elif False:"
assert s.count(a) == 1, ("elif", s.count(a))
_i = s.index(a)
_j = s.rindex("def _smp0():", 0, _i)
_j = s.rindex("\n", 0, _j) + 1
_k = s.index("\n            if not data and spent and tok:", _i)
NEW = '''        async def _src(fn, *a):
            try:
                return await asyncio.wait_for(asyncio.to_thread(fn, *a), 2.2)
            except Exception:
                return []

        async def _smp0():
            pool = ex.get("pair") or ""
            data = _s0
            if pool:
                if len(_s0) < 12:
                    _r = await asyncio.gather(
                        _src(CH.candles, pool, tf, 90, "ton"),
                        _src(CH._dex_candles, pool, tf, 90))
                    for _d in _r:
                        if len(_d) > len(data):
                            data = _d
                    if len(data) < 12:
                        for _alt in ("5", "15", "1"):
                            if str(_alt) == str(tf):
                                continue
                            _d2 = await _src(CH.candles, pool, _alt, 90, "ton")
                            _k2 = max(1, int(CH._SECS.get(tf, 900) / CH._SECS.get(_alt, 60)))
                            if _d2 and _k2 > 1:
                                _d2 = CH._agg(_d2, _k2)
                            if len(_d2) > len(data):
                                data = _d2
                            if len(data) >= 12:
                                break
            if not data and pool:
                _p2 = ""
                try:
                    _p2 = await asyncio.wait_for(
                        asyncio.to_thread(CH.resolve, mint, "ton"), 1.5)
                except Exception:
                    _p2 = ""
                if _p2 and _p2 != pool:
                    _d4 = await _src(CH.candles, _p2, tf, 90, "ton")
                    if len(_d4) > len(data):
                        data = _d4
'''
s = s[: _j] + NEW + s[_k + 1:]
assert s.count("async def _smp0():") == 1, ("smp", s.count("async def _smp0():"))
open(t, "w").write(s)
print("tg ok")
