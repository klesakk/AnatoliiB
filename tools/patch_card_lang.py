import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

# 1) Btn: явный язык вместо глобального CUR
old = '''def Btn(text, data=None, icon=None, style=None, url=None, sw=None):
    text = i18n.localize(CUR["v"], text)'''
assert s.count(old) == 1, "btn def"
s = s.replace(old, '''def Btn(text, data=None, icon=None, style=None, url=None, sw=None, lang=None):
    text = i18n.localize(lang or CUR["v"], text)''')

# 2) _ton_incoming: язык получателя резолвим сразу
old = '''async def _ton_incoming(bot: Bot, tg: int, wid: int, addr: str, mint: str, delta: int):
    try:
        meta = await asyncio.to_thread(TT.token_meta, mint)'''
assert s.count(old) == 1, "incoming head"
s = s.replace(old, '''async def _ton_incoming(bot: Bot, tg: int, wid: int, addr: str, mint: str, delta: int):
    _lg = await asyncio.to_thread(lang_of, tg)
    try:
        meta = await asyncio.to_thread(TT.token_meta, mint)''')

# 3) текст карточки переводим на язык получателя
old = '''    cap += f"<code>{short(mint, 6)}</code>"'''
assert s.count(old) == 1, "cap tail"
s = s.replace(old, '''    cap += f"<code>{short(mint, 6)}</code>"
    cap = i18n.localize(_lg, cap)''')

# 4) кнопки карточки — на том же языке
old = '''    if pid:
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            Btn("Продать", f"sl:{pid}", "sell", "danger"),
            Btn("График", f"ch:{pid}", "hist", "primary")]])
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("Меню", "m:main", "home", "primary")]])'''
assert s.count(old) == 1, "kb"
s = s.replace(old, '''    if pid:
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            Btn("Продать", f"sl:{pid}", "sell", "danger", lang=_lg),
            Btn("График", f"ch:{pid}", "hist", "primary", lang=_lg)]])
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            Btn("Меню", "m:main", "home", "primary", lang=_lg)]])''')

P.write_text(s, encoding="utf-8")
print("patched card lang")
