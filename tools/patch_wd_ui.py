import pathlib

p = pathlib.Path("/opt/pumprdr/tg.py")
s = p.read_text(encoding="utf-8")

a1 = '''    rows = [w for w in rows if (w.get("chain") or "sol") == chain]
    cur = STATE_DATA.get(uid, {}).get("wid") or await _active_wid(uid)
'''
assert s.count(a1) == 1
s = s.replace(a1, a1 + '''    rows.sort(key=lambda w: 0 if w["id"] == cur else 1)
''')

a2 = '''    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('coin', '🪙')} <b>Вывод</b>\\n{DIV}\\n"
                 "Пришли адрес получателя.\\n\\n"
                 "<i>Вывод идёт с выбранного кошелька, комиссию сети платит он же.</i>",
                 kb_cancel())'''
assert s.count(a2) == 1
n2 = '''    _w = None
    try:
        def _g():
            c = _conn()
            try:
                return dict(own(c, cb.from_user.id, int(cb.data[3:])))
            finally:
                c.close()
        _w = await asyncio.to_thread(_g)
    except Exception:
        _w = None
    _src = ""
    if _w:
        try:
            _bal = await balance_of(_w["address"], "ton")
        except Exception:
            _bal = "—"
        _src = f"с кошелька <code>{short(_w['address'], 8)}</code> · {_bal}\\n{DIV}\\n"
    _kbd = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Сменить кошелёк", "m:wal", "wal", "primary")],
        [Btn("Отмена", "m:main", "cross", "danger")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('coin', '🪙')} <b>Вывод</b>\\n{DIV}\\n{_src}"
                 "Пришли адрес получателя.\\n\\n"
                 "<i>комиссию сети платит кошелёк-отправитель</i>", _kbd)'''
s = s.replace(a2, n2)
p.write_text(s, encoding="utf-8")
print("ok")
