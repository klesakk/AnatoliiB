import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    if not pid:
        await screen_main(bot, uid, chat_id, "начни заново")
        return

    def work():'''
assert s.count(old) == 1, "do_sell head"
s = s.replace(old, '''    if not pid:
        await screen_main(bot, uid, chat_id, "начни заново")
        return
    try:
        await render(bot, chat_id, uid,
                     f"{em('sell', '🔴')} <b>продаю {pct}%</b>\\n{DIV}\\n"
                     "<i>собираю маршрут, подписываю, отправляю…</i>\\n"
                     "<i>жди</i>")
    except Exception:
        pass

    def work():''')

P.write_text(s, encoding="utf-8")
print("patched sell wait")
