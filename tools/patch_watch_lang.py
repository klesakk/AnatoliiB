import pathlib
p = pathlib.Path("/opt/pumprdr/tg.py")
s = p.read_text(encoding="utf-8")
old = '''                        _kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("Кошелёк", "m:wal", "wal", "primary")]])'''
new = '''                        _lg = await asyncio.to_thread(lang_of, owner)
                        _cap = i18n.localize(_lg, _cap)
                        _kb = InlineKeyboardMarkup(inline_keyboard=[
                            [Btn("Кошелёк", "m:wal", "wal", "primary", lang=_lg)]])'''
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
p.write_text(s, encoding="utf-8")
print("ok")
