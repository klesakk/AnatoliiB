import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
a = """    _tail = "\\n\\n<i>нажми на позицию, чтобы продать</i>"
    _vals = []
    _need = False
    for p in part:
        hit = _PNLC.get(p["id"])
        if hit and time.time() - hit[0] < 45:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, hit[1], hit[2]))
        else:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, "", 0.0))
            _need = True

    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))

    if _need:
        async def _bgp():
            try:
                _v2 = await asyncio.to_thread(_calc, part)
                _o2, _k2 = _paint(_v2)
                await render(bot, chat_id, uid, "\\n".join(_o2) + _tail,
                             InlineKeyboardMarkup(inline_keyboard=_k2))
            except Exception:
                pass
        asyncio.create_task(_bgp())
"""
b = """    _tail = "\\n\\n<i>нажми на позицию, чтобы продать</i>"
    _vals = []
    _need = False
    for p in part:
        hit = _PNLC.get(p["id"])
        if hit and time.time() - hit[0] < 180:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, hit[1], hit[2]))
        else:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, "", 0.0))
            _need = True
    if _need:
        try:
            _vals = await asyncio.to_thread(_calc, part)
        except Exception:
            pass

    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))
"""
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b, 1), encoding="utf-8")
print("ok")
