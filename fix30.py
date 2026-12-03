p = "tg.py"
s = open(p, encoding="utf-8").read()

old = '    await render(cb.bot, cb.message.chat.id, cb.from_user.id, GUIDE, kb_back())'
new = ('    await render(cb.bot, cb.message.chat.id, cb.from_user.id,\n'
       '                 i18n.GUIDE.get(CUR["v"], i18n.GUIDE["ru"]), kb_back())')
assert old in s, "нет якоря гайда"
s = s.replace(old, new, 1)

old2 = '''    if not await asyncio.to_thread(has_lang):
        await screen_lang(m.bot, m.from_user.id, m.chat.id)
        return'''
new2 = '''    await screen_lang(m.bot, m.from_user.id, m.chat.id)
    return'''
assert old2 in s, "нет гейта"
s = s.replace(old2, new2, 1)

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
