import io
c = "/opt/pumprdr/services/chart.py"
s = open(c).read()
a = "    if len(_rv) >= 12:"
assert s.count(a) == 1
s = s.replace(a, "    if len(_real) >= 4:")

a = '''    if inf.get("holders"):'''
assert s.count(a) == 1
s = s.replace(a, '''    if inf.get("buys") or inf.get("sells"):
        _b.append(("▲ %s · ▼ %s" % (inf.get("buys") or 0, inf.get("sells") or 0), _wt))
    if inf.get("top10") is not None:
        _b.append(("топ-10 %.1f%%" % float(inf["top10"]), _wt))
    if inf.get("lp") is not None:
        _b.append(("LP %.0f%%" % float(inf["lp"]), _gr))
    if inf.get("holders"):''')
open(c, "w").write(s)

t = "/opt/pumprdr/tg.py"
s = open(t).read()
a = '''    _bl = 0.0
    _pt1 = 0.0'''
assert s.count(a) == 1
s = s.replace(a, '''    _bl = 0.0
    _pt1 = 0.0
    _fx = {}''')

a = '''        _r1, _r2 = await asyncio.gather(
            asyncio.wait_for(_ex(), 2.0), _bal(), return_exceptions=True)'''
assert s.count(a) == 1
s = s.replace(a, '''        _r1, _r2 = await asyncio.gather(
            asyncio.wait_for(_ex(), 2.0), _bal(), return_exceptions=True)
        try:
            _fx = await asyncio.wait_for(asyncio.to_thread(TI.fetch, mint), 3.0) or {}
        except Exception:
            _fx = {}''')

a = '''           "ex": ex, "bal": bal, "lo24": lo24, "hi24": hi24, "ohlc": ohlc}'''
assert s.count(a) == 1
s = s.replace(a, '''           "ex": ex, "bal": bal, "lo24": lo24, "hi24": hi24, "ohlc": ohlc,
           "top10": _fx.get("top10"), "lp": _fx.get("lp_locked"),
           "safety": (TI.verdict(_fx)[0] if _fx else ""),
           "buys": (((_fx.get("pair") or {}).get("txns") or {}).get("h24") or {}).get("buys"),
           "sells": (((_fx.get("pair") or {}).get("txns") or {}).get("h24") or {}).get("sells")}''')

a = '''                "rng": rng_pct, "bar": _range_bar(m["lo24"], m["hi24"], m["entry"], m["px"])}'''
assert s.count(a) == 1
s = s.replace(a, '''                "rng": rng_pct, "bar": _range_bar(m["lo24"], m["hi24"], m["entry"], m["px"]),
                "top10": m.get("top10"), "lp": m.get("lp"),
                "buys": m.get("buys"), "sells": m.get("sells")}''')
open(t, "w").write(s)
print("patched")
