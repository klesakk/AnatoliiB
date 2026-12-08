import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
old = ('        await screen_stale(bot, uid, chat_id)\n        return\n    try:\n')
assert s.count(old) == 1, ("anchor", s.count(old))
new = ('        await screen_stale(bot, uid, chat_id)\n        return\n'
       '    await render(bot, chat_id, uid, f"{em(\'hist\', \'🔎\')} <b>Загружаю</b> …")\n'
       '    try:\n')
s = s.replace(old, new, 1)
n = s.count("preview=preview")
assert n == 2, ("prev", n)
s = s.replace("preview=preview", "preview=None")
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
