import pathlib
P = pathlib.Path("services/positions.py")
s = P.read_text(encoding="utf-8")
i = s.index("def current_value(")
j = s.index("def pnl_pct(")
new = '''def _amt(row) -> int:
    try:
        return int(row["amount_raw"] or 0)
    except (TypeError, ValueError, IndexError, KeyError):
        return 0


def entry_ton(row) -> float:
    """Сумма входа в TON из spent_lamports. 0.0, если данных нет."""
    try:
        return int(row["spent_lamports"] or 0) / 1e9
    except (TypeError, ValueError, IndexError, KeyError):
        return 0.0


def current_value(rpc, row) -> float:
    """Стоимость позиции в TON: кривая, затем Ston, затем Solana."""
    amt = _amt(row)
    if amt <= 0:
        return 0.0
    mint = row["mint"]
    try:
        if TT.is_curve(mint):
            return TT.quote_sell_curve(mint, amt)["net"] / 1e9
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


'''
s = s[:i] + new + s[j:]
old_pnl = '''def pnl_pct(rpc, row):
    base = row["spent_lamports"] / 1e9
    if base == 0:
        return 0.0'''
assert s.count(old_pnl) == 1, "pnl_pct"
s = s.replace(old_pnl, '''def pnl_pct(rpc, row):
    base = entry_ton(row)
    if base == 0:
        return None''')
P.write_text(s, encoding="utf-8")
print("patched")
