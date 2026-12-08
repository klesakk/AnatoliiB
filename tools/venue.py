import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
a = "def buy(conn, cfg, wallet_id, mint, nano, slip_bps=SLIP_BPS, quick=False, have_hint=0):\n"
assert s.count(a) == 1, ("a", s.count(a))
block = '''_VENUE: dict = {}


def _venue(mint: str) -> str:
    """Где торгуется токен: pool (реальный пул), presale (кривая) или dex."""
    hit = _VENUE.get(mint)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    v = ""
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
    if len(_VENUE) > 500:
        _VENUE.clear()
    _VENUE[mint] = (time.time(), v)
    return v


'''
s = s.replace(a, block + a, 1)
b = '''def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS):
    try:
        if _is_curve(mint, "dex"):
            return sell_dex(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    except SwapError:
        raise
    except Exception:
        pass
    if is_curve(mint):
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
'''
assert s.count(b) == 1, ("b", s.count(b))
c = '''def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS):
    _v0 = _venue(mint)
    if _v0 == "presale":
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    if _v0 == "dex":
        return sell_dex(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
'''
s = s.replace(b, c, 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "services/positions.py"
s2 = io.open(p2, encoding="utf-8").read()
d = '''    try:
        if TT._is_curve(mint, "dex"):
            import services.chart as _ch
            tr = _ch._dex_trades(TT._raw(mint))
            if tr:
                return float(tr[-1][1])
    except Exception:
        pass
'''
assert s2.count(d) == 1, ("d", s2.count(d))
e = '''    try:
        _v = TT._venue(mint)
        if _v == "dex":
            import services.chart as _ch
            tr = _ch._dex_trades(TT._raw(mint))
            if tr:
                return float(tr[-1][1])
        elif _v == "pool":
            return 0.0
    except Exception:
        pass
'''
s2 = s2.replace(d, e, 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
