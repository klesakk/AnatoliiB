import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = '''    if _need:
        try:
            _vals = await asyncio.to_thread(_calc, part)
        except Exception:
            pass

    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))
    if _need:
        try:
            _v2 = await asyncio.to_thread(_calc, part)
            if _v2 != _vals:
                _o2, _k2 = _paint(_v2)
                await render(bot, chat_id, uid, "\\n".join(_o2) + _tail,
                             InlineKeyboardMarkup(inline_keyboard=_k2))
        except Exception:
            pass
'''
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
