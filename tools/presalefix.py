import io
p = "services/positions.py"
s = io.open(p, encoding="utf-8").read()
a = '''    try:
        if TT._is_curve(mint):
            import services.chart as _ch
            tr = _ch._dex_trades(TT._raw(mint))
            if tr:
                return float(tr[-1][1])
    except Exception:
        pass
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''    try:
        if TT._is_curve(mint, "dex"):
            import services.chart as _ch
            tr = _ch._dex_trades(TT._raw(mint))
            if tr:
                return float(tr[-1][1])
    except Exception:
        pass
'''
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "services/ton_trading.py"
s2 = io.open(p2, encoding="utf-8").read()
c = '''    min_out = 1
    try:
        import services.chart as _ch
        _tr = _ch._dex_trades(_raw(mint))
        _p = float(_tr[-1][1]) if _tr else 0.0
        slip = max(150, int(slip_bps or 0))
        if _p > 0:
            min_out = max(1, int(int(nano) / _p) * (10000 - slip) // 10000)
        else:
            d = bonding_data(mint)
            x, y = int(d[1]), int(d[3])
            if x > 0 and y > 0:
                gross = y * int(nano) // (x + int(nano))
                min_out = max(1, gross * (10000 - slip) // 10000)
    except Exception:
        pass
'''
assert s2.count(c) == 1, ("c", s2.count(c))
d = '''    min_out = 1
    try:
        d = bonding_data(mint)
        x, y = int(d[1]), int(d[3])
        if x > 0 and y > 0:
            gross = y * int(nano) // (x + int(nano))
            slip = max(150, int(slip_bps or 0))
            min_out = max(1, gross * (10000 - slip) // 10000)
    except Exception:
        pass
'''
s2 = s2.replace(c, d, 1)
io.open(p2, "w", encoding="utf-8").write(s2)

p3 = "services/tokeninfo.py"
s3 = io.open(p3, encoding="utf-8").read()
e = '            out["pair"]["pairAddress"] = _cv\n            out["pair"]["dexId"] = "curve"\n'
assert s3.count(e) == 1, ("e", s3.count(e))
s3 = s3.replace(e, '            out["pair"]["pairAddress"] = _cv\n            out["pair"]["dexId"] = "presale"\n', 1)
f = '        _is_cv = (out.get("pair") or {}).get("dexId") == "curve"\n'
assert s3.count(f) == 1, ("f", s3.count(f))
g = '''        _pdx = (out.get("pair") or {}).get("dexId")
        if _pdx == "presale" and (out.get("pair") or {}).get("pairAddress"):
            try:
                import services.chart as _ch9
                import services.ton_trading as _tt9
                _bd9 = _tt9.bonding_data(addr)
                _x9, _y9 = int(_bd9[1]), int(_bd9[3])
                if _x9 > 0 and _y9 > 0:
                    _pn9 = _x9 / _y9
                    out["pair"]["priceNative"] = repr(_pn9)
                    _u9 = float(_ch9._tonusd() or 0)
                    if _u9:
                        out["pair"]["priceUsd"] = repr(_pn9 * _u9)
                        _pr = _pn9 * _u9
            except Exception:
                pass
        _is_cv = _pdx == "curve"
'''
s3 = s3.replace(f, g, 1)
io.open(p3, "w", encoding="utf-8").write(s3)
print("ok")
