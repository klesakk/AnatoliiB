import io
p = "services/positions.py"
s = io.open(p, encoding="utf-8").read()
a = '''def current_price_ton(row) -> float:
    """Маржинальная цена в TON за жетон из кривой: (X/Y) * 10**dec / 1e9."""
    mint = _get(row, "mint")
    if not mint:
        return 0.0
    try:
        if not TT.is_curve(mint):
            return 0.0
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''def current_price_ton(row) -> float:
    """Маржинальная цена в TON за жетон: последняя реальная сделка, затем резервы."""
    mint = _get(row, "mint")
    if not mint:
        return 0.0
    try:
        if TT._is_curve(mint):
            import services.chart as _ch
            tr = _ch._dex_trades(TT._raw(mint))
            if tr:
                return float(tr[-1][1])
    except Exception:
        pass
    try:
        if not TT.is_curve(mint):
            return 0.0
'''
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "services/tokeninfo.py"
s2 = io.open(p2, encoding="utf-8").read()
a2 = '        if not _pr and (out.get("pair") or {}).get("pairAddress"):\n'
assert s2.count(a2) == 1, ("a2", s2.count(a2))
b2 = ('        _is_cv = (out.get("pair") or {}).get("dexId") == "curve"\n'
      '        if (not _pr or _is_cv) and (out.get("pair") or {}).get("pairAddress"):\n')
s2 = s2.replace(a2, b2, 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
