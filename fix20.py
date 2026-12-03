p = "tg.py"
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    assert old in s, "нет якоря: " + old[:45]
    s = s.replace(old, new, 1)

i = open("services/i18n.py", encoding="utf-8").read()
if '"Язык":' not in i:
    i = i.replace('"Аккаунт":', '"Язык": {"en": "Language", "zh": "语言", "es": "Idioma", "tr": "Dil"},\n"Аккаунт":', 1)
    open("services/i18n.py", "w", encoding="utf-8", newline="\n").write(i)

rep("from aiogram import Bot, Dispatcher, F", "from aiogram import BaseMiddleware, Bot, Dispatcher, F")
rep("import services.engines as engines", "import services.engines as engines\nimport services.i18n as i18n")

rep("MTYPE: dict[int, str] = {}", r'''MTYPE: dict[int, str] = {}
LANG: dict[int, str] = {}
CUR = {"v": i18n.DEFAULT}

def lang_of(uid: int) -> str:
    if uid in LANG:
        return LANG[uid]
    try:
        c = _conn()
        try:
            row = c.execute("SELECT lang FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        finally:
            c.close()
    except Exception:
        return i18n.DEFAULT
    val = (row["lang"] if row and row["lang"] else "") or i18n.DEFAULT
    LANG[uid] = val
    return val

def set_lang(uid: int, code: str) -> None:
    LANG[uid] = code
    c = _conn()
    try:
        c.execute("INSERT INTO clients (email, telegram_id) VALUES (?,?)", (f"tg{uid}@local", uid))
        c.execute("UPDATE clients SET lang = ? WHERE telegram_id = ?", (code, uid))
        c.commit()
    finally:
        c.close()

class LangMW(BaseMiddleware):
    async def __call__(self, handler, event, data):
        u = getattr(event, "from_user", None)
        if u:
            CUR["v"] = await asyncio.to_thread(lang_of, u.id)
        return await handler(event, data)''')

rep('''        if "ref_paid" not in cols:
            c.execute("ALTER TABLE clients ADD COLUMN ref_paid INTEGER NOT NULL DEFAULT 0")''',
'''        if "ref_paid" not in cols:
            c.execute("ALTER TABLE clients ADD COLUMN ref_paid INTEGER NOT NULL DEFAULT 0")
        if "lang" not in cols:
            c.execute("ALTER TABLE clients ADD COLUMN lang TEXT")''')

rep('def Btn(text, data=None, icon=None, style=None, url=None):\n    base = {"text": text}',
    'def Btn(text, data=None, icon=None, style=None, url=None):\n    text = i18n.word(CUR["v"], text)\n    base = {"text": text}')

rep("    mid = MID.get(uid)\n    cur = MTYPE.get(uid)",
    "    text = i18n.localize(CUR[\"v\"], text)\n    mid = MID.get(uid)\n    cur = MTYPE.get(uid)")

rep('        [Btn("Гайд", "m:guide", "help", "primary")]])',
    '        [Btn("🌐 Язык", "m:lang", "help", "primary")],\n        [Btn("Гайд", "m:guide", "help", "primary")]])')

rep("@dp.message(CommandStart())", r'''async def screen_lang(bot: Bot, uid: int, chat_id: int, note: str = ""):
    text = (f"{em('help','🌐')} <b>Язык / Language</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + "<i>Выбери язык бота. Меняется кнопкой 🌐 в меню.</i>")
    rows, pair = [], []
    for code, label in i18n.LANGS:
        pair.append(Btn(label, f"lang:{code}", "star"))
        if len(pair) == 2:
            rows.append(pair)
            pair = []
    if pair:
        rows.append(pair)
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data.startswith("lang:"))
async def cb_lang(cb: CallbackQuery):
    code = cb.data[5:]
    if code not in {c for c, _ in i18n.LANGS}:
        await cb.answer()
        return
    await asyncio.to_thread(set_lang, cb.from_user.id, code)
    CUR["v"] = code
    await cb.answer("ok")
    await screen_main(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data == "m:lang")
async def cb_lang_menu(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_lang(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.message(CommandStart())''')

rep('''    await screen_main(m.bot, m.from_user.id, m.chat.id)

@dp.message(Command("menu"))''',
'''    def has_lang():
        c = _conn()
        try:
            r = c.execute("SELECT lang FROM clients WHERE telegram_id = ?", (m.from_user.id,)).fetchone()
            return bool(r and r["lang"])
        finally:
            c.close()
    if not await asyncio.to_thread(has_lang):
        await screen_lang(m.bot, m.from_user.id, m.chat.id)
        return
    await screen_main(m.bot, m.from_user.id, m.chat.id)

@dp.message(Command("menu"))''')

rep("    await dp.start_polling(bot)",
    "    dp.message.middleware(LangMW())\n    dp.callback_query.middleware(LangMW())\n    await dp.start_polling(bot)")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
