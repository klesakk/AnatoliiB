import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

a = '"SELECT id, entry_price, spent_lamports FROM positions"'
assert s.count(a) == 1, "select"
s = s.replace(a, '"SELECT id, mint, amount_raw, entry_price, spent_lamports FROM positions"')

old = '''    worth = (tok * px / usd) if usd else 0.0
    spent = (int(pos["spent_lamports"] or 0) / LAMPORTS) if pos else 0.0
    entry = float(pos["entry_price"] or 0) if pos else 0.0
    pnl = ((worth - spent) / spent * 100) if spent else 0.0'''
assert s.count(old) == 1, "worth"
s = s.replace(old, '''    worth = 0.0
    if pos:
        try:
            worth = float(await asyncio.to_thread(Pos.current_value, None, pos))
        except Exception:
            worth = 0.0
    if worth <= 0 and usd and px > 0:
        worth = tok * px / usd
    spent = Pos.entry_ton(pos) if pos else 0.0
    entry = float(pos["entry_price"] or 0) if pos else 0.0
    pnl = ((worth - spent) / spent * 100) if (spent and worth > 0) else None''')

old = r'''    cap = (f"{em('drop', '💧')} <b>получено · {sym}</b>\n{DIV}\n"
           f"<b>+{tok:,.4f} {sym}</b> · ~{worth:.6f} TON\n")
    if pid:
        cap += f"позиция #{pid} · PnL <b>{pnl:+.2f}%</b>\n"'''
assert s.count(old) == 1, "cap"
s = s.replace(old, r'''    w_txt = f"~{worth:.6f} TON" if worth > 0 else "<i>цена ещё не проиндексирована</i>"
    cap = (f"{em('drop', '💧')} <b>получено · {sym}</b>\n{DIV}\n"
           f"<b>+{tok:,.4f} {sym}</b> · {w_txt}\n")
    if pid:
        p_txt = f"{pnl:+.2f}%" if pnl is not None else "—"
        cap += f"позиция #{pid} · PnL <b>{p_txt}</b>\n"''')
P.write_text(s, encoding="utf-8")
print("patched")
