import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('''    chart = ""
    net = _net0
    pl, cd = None, []''',
  '''    _kb0 = InlineKeyboardMarkup(inline_keyboard=rows)
    _hc0 = _CARD_C.get(mint)
    if _hc0 and time.time() - _hc0[0] < 15:
        await render(bot, chat_id, uid, "\\n".join(lines), _kb0, preview=preview, img=_hc0[1])
        return
    await render(bot, chat_id, uid, "\\n".join(lines), _kb0, preview=preview)

    chart = ""
    net = _net0
    pl, cd = None, []''')
r('    c.execute("PRAGMA synchronous=NORMAL")',
  '''    c.execute("PRAGMA synchronous=NORMAL")
    c.execute("CREATE INDEX IF NOT EXISTS ix_pos_wallet_status ON positions(wallet_id, status)")
    c.execute("CREATE INDEX IF NOT EXISTS ix_pos_mint_status ON positions(mint, status)")
    c.execute("CREATE INDEX IF NOT EXISTS ix_clients_tg ON clients(telegram_id)")''')
p.write_text(s, encoding="utf-8")
print("ok")
