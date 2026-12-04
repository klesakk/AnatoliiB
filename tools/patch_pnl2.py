import pathlib

P = pathlib.Path("services/positions.py")
s = P.read_text(encoding="utf-8")
if "def current_gross" not in s:
    old = "def pnl_pct(rpc, row):"
    assert s.count(old) == 1, "pnl_pct"
    s = s.replace(old, '''def current_gross(rpc, row) -> float:
    """Стоимость до налога на продажу: PnL не должен считать налог просадкой."""
    amt = _amt(row)
    mint = _get(row, "mint")
    if amt <= 0 or not mint:
        return 0.0
    try:
        if TT.is_curve(mint):
            return TT.quote_sell_curve(mint, amt)["gross"] / 1e9
    except Exception:
        pass
    try:
        return TT.quote_sell(mint, amt)["ask_units"] / 1e9
    except Exception:
        pass
    try:
        return P.sell_preview(rpc, mint, amt)["out_sol"]
    except Exception:
        return 0.0


def pnl_pct(rpc, row):''')
    P.write_text(s, encoding="utf-8")

T = pathlib.Path("tg.py")
s = T.read_text(encoding="utf-8")
if "gross = float" not in s:
    old = '''    worth = 0.0
    if pos:
        try:
            worth = float(await asyncio.to_thread(Pos.current_value, None, pos))
        except Exception:
            worth = 0.0
    if worth <= 0 and usd and px > 0:
        worth = tok * px / usd
    spent = Pos.entry_ton(pos) if pos else 0.0
    entry = float(pos["entry_price"] or 0) if pos else 0.0
    pnl = ((worth - spent) / spent * 100) if (spent and worth > 0) else None'''
    assert s.count(old) == 1, "pnl"
    s = s.replace(old, '''    worth = 0.0
    gross = 0.0
    if pos:
        try:
            worth = float(await asyncio.to_thread(Pos.current_value, None, pos))
        except Exception:
            worth = 0.0
        try:
            gross = float(await asyncio.to_thread(Pos.current_gross, None, pos))
        except Exception:
            gross = 0.0
    if worth <= 0 and usd and px > 0:
        worth = tok * px / usd
        gross = gross or worth
    spent = Pos.entry_ton(pos) if pos else 0.0
    entry = float(pos["entry_price"] or 0) if pos else 0.0
    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else None''')
    T.write_text(s, encoding="utf-8")
print("done")
