from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub("async def screen_positions(bot: Bot, uid: int, chat_id: int):",
    "async def screen_positions(bot: Bot, uid: int, chat_id: int, page: int = 0):", "sig")

sub('''    rows = await asyncio.to_thread(work)
    lines = [f"{em('pos','📊')} <b>Позиции</b> · {len(rows)}", DIV]''',
'''    rows = await asyncio.to_thread(work)
    _total = len(rows)
    _pages = max(1, (_total + 7) // 8)
    if page < 0:
        page = 0
    if page >= _pages:
        page = _pages - 1
    part = rows[page * 8:(page + 1) * 8]
    _pg = (" · стр. %d/%d" % (page + 1, _pages)) if _pages > 1 else ""
    lines = [f"{em('pos','📊')} <b>Позиции</b> · {_total}{_pg}", DIV]''', "slice")

sub("    def _calc():", "    def _calc(_part):", "calc sig")
sub("            return list(ex.map(one, rows[:8]))",
    "            return list(ex.map(one, _part))", "calc map")

sub('''        out = [f"{em('pos','📊')} <b>Позиции</b> · {len(rows)}", DIV]''',
    '''        out = [f"{em('pos','📊')} <b>Позиции</b> · {_total}{_pg}", DIV]''', "paint head")

sub("        for p, (spent, pnl, dd) in zip(rows[:8], vals):",
    "        for p, (spent, pnl, dd) in zip(part, vals):", "paint zip")

sub('''        kb2.append([Btn("Обновить", "m:pos", "set", "primary")])''',
'''        if _pages > 1:
            _nav = []
            if page > 0:
                _nav.append(Btn("◀", "pospg:%d" % (page - 1), None, "primary"))
            _nav.append(Btn("%d/%d" % (page + 1, _pages), "pospg:%d" % page, None, "primary"))
            if page < _pages - 1:
                _nav.append(Btn("▶", "pospg:%d" % (page + 1), None, "primary"))
            kb2.append(_nav)
        kb2.append([Btn("Обновить", "m:pos", "set", "primary")])''', "nav")

sub("    for p in rows[:8]:", "    for p in part:", "vals loop")

sub('''    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))
    if not _need:
        return
    try:
        _vals = await asyncio.to_thread(_calc)
    except Exception:
        return
    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))''',
'''    if _need:
        try:
            _vals = await asyncio.to_thread(_calc, part)
        except Exception:
            pass
    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))

@dp.callback_query(F.data.startswith("pospg:"))
async def cb_pospg(cb: CallbackQuery):
    try:
        await cb.answer()
    except Exception:
        pass
    try:
        n = int(cb.data.split(":", 1)[1] or 0)
    except Exception:
        n = 0
    await screen_positions(cb.bot, cb.from_user.id, cb.message.chat.id, n)''', "single render + handler")

p.write_text(s, encoding="utf-8")
print("written")
