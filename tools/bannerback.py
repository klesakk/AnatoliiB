import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
a1 = '        await render(bot, chat_id, uid, (note + "\\n\\n" if note else "") + text, kb_main(False, chain, 0.0))'
a2 = '    await render(bot, chat_id, uid, "\\n".join(head), kb_main(True, chain, total))'
assert s.count(a1) == 1 and s.count(a2) == 1
s = s.replace(a1, a1[:-1] + ", photo=True)")
s = s.replace(a2, a2[:-1] + ", photo=True)")
p.write_text(s, encoding="utf-8")
print("banner back")
