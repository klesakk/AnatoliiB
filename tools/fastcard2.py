import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
if "Загружаю</b>" not in s:
    old = ('        await screen_stale(bot, uid, chat_id)\n        return\n    try:\n')
    assert s.count(old) == 1, ("anchor", s.count(old))
    new = ('        await screen_stale(bot, uid, chat_id)\n        return\n'
           '    await render(bot, chat_id, uid, f"{em(\'hist\', \'🔎\')} <b>Загружаю</b> …")\n'
           '    try:\n')
    s = s.replace(old, new, 1)
i = s.index("async def show_card(")
j = s.index("\n@dp.message(", i)
seg = s[i:j]
assert seg.count("preview=preview") == 2, ("prev", seg.count("preview=preview"))
s = s[:i] + seg.replace("preview=preview", "preview=None") + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
