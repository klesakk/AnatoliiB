import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
i = s.index("def _is_curve(mint: str) -> bool:")
j = s.index("\n\ndef buy_dex(", i)
old = s[i:j]
assert "DEX_BUY, DEX_SELL" in old, "shape"
new = '''def _ops_of(mint: str) -> frozenset:
    """Curve ops seen on the jetton master; empty when the token is not a curve."""
    hit = _CURVE_MEM.get(mint)
    if hit is not None:
        return hit
    ops = set()
    r = _raw(mint)
    if r:
        try:
            import base64
            from pytoniq_core import Cell
            resp = requests.get("https://toncenter.com/api/v3/transactions",
                                params={"account": r, "limit": 25, "include_msg_body": "true"},
                                timeout=6)
            for t in ((resp.json() or {}).get("transactions") or []):
                b = ((t.get("in_msg") or {}).get("message_content") or {}).get("body") or ""
                if not b:
                    continue
                try:
                    c = Cell.one_from_boc(base64.b64decode(b + "=" * (-len(b) % 4)))
                except Exception:
                    continue
                s0 = c.begin_parse()
                if s0.remaining_bits >= 32:
                    op = s0.load_uint(32)
                    if op in (DEX_BUY, DEX_SELL, CURVE_BUY, CURVE_SELL):
                        ops.add(op)
        except Exception:
            ops = set()
    res = frozenset(ops)
    if len(_CURVE_MEM) > 2000:
        _CURVE_MEM.clear()
    _CURVE_MEM[mint] = res
    return res


def _is_curve(mint: str, kind: str = "") -> bool:
    ops = _ops_of(mint)
    if not ops:
        return False
    if kind == "dex":
        return bool(ops & {DEX_BUY, DEX_SELL})
    if kind == "pre":
        return bool(ops & {CURVE_BUY, CURVE_SELL})
    return True'''
s = s[:i] + new + s[j:]
a1 = "        if _is_curve(mint):\n            return buy_dex("
assert s.count(a1) == 1, ("a1", s.count(a1))
s = s.replace(a1, '        if _is_curve(mint, "dex"):\n            return buy_dex(', 1)
a2 = "        if _is_curve(mint):\n            return sell_dex("
assert s.count(a2) == 1, ("a2", s.count(a2))
s = s.replace(a2, '        if _is_curve(mint, "dex"):\n            return sell_dex(', 1)
a3 = '''    min_out = 1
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
assert s.count(a3) == 1, ("a3", s.count(a3))
b3 = '''    min_out = 1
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
s = s.replace(a3, b3, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
