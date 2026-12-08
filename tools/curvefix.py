"""Build the pair from the curve even without price data; give bars real bodies.

Run: ./.venv/bin/python tools/curvefix.py
"""
import io

T = "services/tokeninfo.py"
s = io.open(T, encoding="utf-8").read()

a = '''    if out.get("pair") and not out["pair"].get("pairAddress"):
        try:
            import services.ton_trading as _tt
            _cv = _tt.presale_of(addr)
            if _cv:
                out["pair"]["pairAddress"] = _cv
                out["pair"]["dexId"] = "curve"
        except Exception:
            pass
'''
assert s.count(a) == 1, "curve: %d" % s.count(a)
s = s.replace(a, '''    if not (out.get("pair") or {}).get("pairAddress"):
        try:
            import services.ton_trading as _tt
            _cv = _tt.presale_of(addr)
            if _cv:
                if not out.get("pair"):
                    out["pair"] = {"chainId": "ton", "dexId": "curve",
                                   "baseToken": {"address": addr,
                                                 "name": jm.get("name") or "",
                                                 "symbol": jm.get("symbol") or ""},
                                   "info": {"imageUrl": jm.get("image"), "socials": []}}
                out["pair"]["pairAddress"] = _cv
                out["pair"]["dexId"] = "curve"
        except Exception:
            pass
''')

b = '''    try:
        _pr = _f((out.get("pair") or {}).get("priceUsd"))
        _sup = _f(meta.get("total_supply")) / 1e9
'''
assert s.count(b) == 1, "fdv: %d" % s.count(b)
s = s.replace(b, '''    try:
        _pr = _f((out.get("pair") or {}).get("priceUsd"))
        if not _pr and (out.get("pair") or {}).get("pairAddress"):
            import services.chart as _ch
            _cs = _ch._dex_candles(out["pair"]["pairAddress"], "15", 2)
            if _cs:
                _pr = float(_cs[-1]["c"])
                out["pair"]["priceUsd"] = repr(_pr)
        _sup = _f(meta.get("total_supply")) / 1e9
''')
io.open(T, "w", encoding="utf-8").write(s)

C = "services/chart.py"
c = io.open(C, encoding="utf-8").read()
i = c.index("def _dex_candles(")
j = c.index("    out = []\n", i)
k = c.index("\n    return out\n", j)
NEW = '''    out = []
    prev = 0.0
    for b in sorted(buckets)[-limit:]:
        o, h, l, cc = buckets[b]
        if prev:
            o = prev
        prev = cc
        hi = max(o, h, cc)
        lo = min(o, l, cc)
        pad = (hi or 1.0) * 0.0006
        out.append({"t": b, "o": o, "h": hi + pad, "l": max(lo - pad, 1e-12), "c": cc})
    return out
'''
c = c[:j] + NEW + c[k + 1:]
io.open(C, "w", encoding="utf-8").write(c)
print("ok")
