import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
n6 = s.count("timeout=6"); n8 = s.count("timeout=8")
assert n6 >= 5 and n8 >= 3, (n6, n8)
s = s.replace("timeout=6", "timeout=4").replace("timeout=8", "timeout=4")
io.open(p, "w", encoding="utf-8").write(s)

p2 = "tg.py"
s2 = io.open(p2, encoding="utf-8").read()
a = ('async def show_card(bot: Bot, uid: int, chat_id: int, mint: str):\n'
     '    if not mint:\n'
     '        await screen_stale(bot, uid, chat_id)\n'
     '        return\n')
assert s2.count(a) == 1, ("a", s2.count(a))
s2 = s2.replace(a, a + '    await render(bot, chat_id, uid, f"{em(\'hist\', \'🔎\')} <b>Загружаю</b> …")\n', 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
