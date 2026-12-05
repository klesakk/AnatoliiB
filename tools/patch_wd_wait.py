import pathlib
p = pathlib.Path("/opt/pumprdr/tg.py")
s = p.read_text(encoding="utf-8")
a = '''    try:
        sig = await asyncio.to_thread(send)
    except Exception as e:
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Перевод не прошёл</b>\\n<code>{str(e)[:180]}</code>", kb_back())'''
assert s.count(a) == 1
n = '''    await render(m.bot, chat_id, uid,
                 f"⏳ <b>Отправляю {sol_str(lamports / LAMPORTS)} {unit}</b>\\n{DIV}\\n"
                 f"на <code>{short(to, 8)}</code>\\n"
                 "<i>подписываю и отправляю в сеть, жду подтверждения…</i>")
    try:
        sig = await asyncio.to_thread(send)
    except Exception as e:
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Перевод не прошёл</b>\\n<code>{str(e)[:180]}</code>", kb_back())'''
p.write_text(s.replace(a, n), encoding="utf-8")
print("ok")
