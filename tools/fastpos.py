import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
a = '''    v = ""
    try:
        import services.tokeninfo as _ti
        p = (_ti._fetch_ton(mint) or {}).get("pair") or {}
        pa = p.get("pairAddress") or ""
        if pa and _ti._raw(pa) != _ti._raw(mint):
            v = "pool"
        elif p.get("dexId") == "presale":
            v = "presale"
    except Exception:
        v = ""
    if not v:
        ops = _ops_of(mint)
        if ops & {DEX_BUY, DEX_SELL}:
            v = "dex"
        elif ops:
            v = "presale"
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''    v = ""
    ops = _ops_of(mint)
    if ops & {DEX_BUY, DEX_SELL}:
        v = "dex"
    elif ops:
        v = "presale"
'''
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "tg.py"
s2 = io.open(p2, encoding="utf-8").read()
c = '''    try:
        _usd = float(await asyncio.to_thread(ton.price_usd)) or 0.0
    except Exception:
        _usd = 0.0
'''
assert s2.count(c) == 1, ("c", s2.count(c))
d = '''    _usd = 0.0
    if _USDC["t"] and time.time() - _USDC["t"] < 30:
        _usd = _USDC["v"]
    else:
        try:
            _usd = float(await asyncio.to_thread(ton.price_usd)) or 0.0
            if _usd:
                _USDC["v"], _USDC["t"] = _usd, time.time()
        except Exception:
            _usd = 0.0
'''
s2 = s2.replace(c, d, 1)
e = "        with ThreadPoolExecutor(8) as ex:\n            return list(ex.map(one, _part))\n"
assert s2.count(e) == 1, ("e", s2.count(e))
s2 = s2.replace(e, "        with ThreadPoolExecutor(4) as ex:\n            return list(ex.map(one, _part))\n", 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
