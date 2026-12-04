import pathlib

P = pathlib.Path("services/positions.py")
s = P.read_text(encoding="utf-8")
old = '''def pnl_pct(rpc, row):'''
assert s.count(old) == 1, "anchor"
s = s.replace(old, '''def current_price_ton(row) -> float:
    """Маржинальная цена в TON за жетон из кривой: (X/Y) * 10**dec / 1e9."""
    mint = _get(row, "mint")
    if not mint:
        return 0.0
    try:
        if not TT.is_curve(mint):
            return 0.0
        d = TT.bonding_data(mint)
        x, y = int(d[1]), int(d[3])
        if x <= 0 or y <= 0:
            return 0.0
        dec = int(_get(row, "token_decimals") or 9)
        return (x / y) * (10 ** dec) / 1e9
    except Exception:
        return 0.0


def pnl_pct(rpc, row):''')
P.write_text(s, encoding="utf-8")

T = pathlib.Path("tg.py")
s = T.read_text(encoding="utf-8")
old = '''    px = float(_p0 or ex.get("price") or 0)'''
assert s.count(old) == 1, "px"
s = s.replace(old, '''    px = float(_p0 or ex.get("price") or 0)
    if px <= 0:
        try:
            _pt = float(await asyncio.to_thread(Pos.current_price_ton, pos))
        except Exception:
            _pt = 0.0
        if _pt > 0 and usd:
            px = _pt * usd''')
T.write_text(s, encoding="utf-8")
print("patched price")
