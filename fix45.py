# -*- coding: utf-8 -*-
import pathlib, py_compile

P = pathlib.Path('/opt/pumprdr/tg.py')
s = P.read_text(encoding='utf-8')
if '# == GUEST2 ==' in s:
    print('already patched'); raise SystemExit

# 0) mode labels
s = s.replace('''            "balance": "баланса", "positions": "позиций"}.get(mode, "сделок")''',
              '''            "balance": "баланса", "positions": "позиций",
            "copy": "копитрейдинга", "snipe": "снайпов"}.get(mode, "сделок")''')

# 1) new state
a = 'class S(StatesGroup):\n    imp = State()\n'
assert s.count(a) == 1, "state anchor"
s = s.replace(a, a + '    search = State()\n')

# 2) extract the amount-screen body from st_buy_mint
START = '''    await render(m.bot, chat_id, uid, f"{em('bolt', '⚡️')} собираю данные по токену…", kb_cancel())'''
END = '''    await render(m.bot, chat_id, uid, "\\n".join(lines),
                 InlineKeyboardMarkup(inline_keyboard=kb_rows), preview=preview)'''
i0 = s.index(START)
i1 = s.index(END) + len(END)
BODY = s[i0:i1]

FUNC = ('# == GUEST2 ==\nasync def show_token_amount(bot: Bot, uid: int, chat_id: int, mint: str, state: FSMContext):\n'
        '    wid = STATE_DATA.get(uid, {}).get("wid")\n' + BODY + '\n\n')

b = '@dp.message(S.buy_mint, ~F.text.startswith("/"))'
assert s.count(b) == 1, "st_buy_mint anchor"
s = s.replace(b, FUNC + b)

# replace body tail in st_buy_mint with the call
i0 = s.index(START)
i1 = s.index(END) + len(END)
s = s[:i0] + '    await show_token_amount(m.bot, uid, chat_id, mint, state)\n' + s[i1:]

# 3) m:search -> real search
c = '''@dp.callback_query(F.data == "m:search")
async def cb_search(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await pick_wallet(cb.bot, cb.from_user.id, cb.message.chat.id, "bw", "buy")'''
assert s.count(c) == 1, "cb_search anchor"

C2 = '''@dp.callback_query(F.data == "m:search")
async def cb_search(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await state.set_state(S.search)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('hist', '🔎')} <b>Поиск токена</b>\\n{DIV}\\n"
                 "Пришли адрес токена — покажу карту, график, объёмы, ликвидность и держателей.\\n\\n"
                 "<i>Кошелёк не нужен. Подойдёт и ссылка pump.fun.</i>", kb_cancel())

async def show_card(bot: Bot, uid: int, chat_id: int, mint: str):
    await render(bot, chat_id, uid, f"{em('bolt', '⚡️')} собираю данные по токену…", kb_cancel())
    info = await asyncio.to_thread(TI.fetch, mint)
    try:
        r = await asyncio.to_thread(Rug.evaluate, mint)
        info.setdefault("rug", {})["score_normalised"] = r.get("score", 0)
    except Exception:
        pass
    STATE_DATA[uid] = {**STATE_DATA.get(uid, {}), "mint": mint, "info": info}
    lines, preview = token_card(mint, info)
    rows = [[Btn("Купить", "card:buy", "buy", "success")],
            [Btn("Обновить", "card:ref", "hist", "primary")],
            token_links(mint, info.get("pair"))[0],
            [Btn("Меню", "m:main", "home")]]
    await render(bot, chat_id, uid, "\\n".join(lines),
                 InlineKeyboardMarkup(inline_keyboard=rows), preview=preview)

@dp.message(S.search, ~F.text.startswith("/"))
async def st_search(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        mint = extract_mint(m.text)
    except ValueError:
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Адрес не распознан</b>\\n\\n"
                     "Нужен адрес токена (32–44 символа) или ссылка pump.fun.", kb_cancel())
        return
    await state.clear()
    await show_card(m.bot, uid, chat_id, mint)

@dp.callback_query(F.data == "card:ref")
async def cb_card_ref(cb: CallbackQuery):
    await cb.answer()
    mint = STATE_DATA.get(cb.from_user.id, {}).get("mint")
    if mint:
        await show_card(cb.bot, cb.from_user.id, cb.message.chat.id, mint)

@dp.callback_query(F.data == "card:buy")
async def cb_card_buy(cb: CallbackQuery, state: FSMContext):
    uid, chat_id = cb.from_user.id, cb.message.chat.id
    mint = STATE_DATA.get(uid, {}).get("mint")
    if not mint:
        await cb.answer("начни заново")
        await screen_main(cb.bot, uid, chat_id)
        return
    await cb.answer()
    if not await has_wallet(uid):
        STATE_DATA.setdefault(uid, {})["pending"] = "buy"
        await screen_need_wallet(cb.bot, uid, chat_id, "buy")
        return

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return W.list_for(c, cl["id"])
        finally:
            c.close()

    rows = await asyncio.to_thread(work)
    if not rows:
        await screen_need_wallet(cb.bot, uid, chat_id, "buy")
        return
    STATE_DATA.setdefault(uid, {})["wid"] = rows[0]["id"]
    await show_token_amount(cb.bot, uid, chat_id, mint, state)'''
s = s.replace(c, C2)

# 4) gate copy / snipe screens
for fn, mode in (('screen_copy', 'copy'), ('screen_snipe', 'snipe')):
    d = f'async def {fn}(bot: Bot, uid: int, chat_id: int, note: str = ""):\n'
    assert s.count(d) == 1, fn + " anchor"
    s = s.replace(d, d + (f'    if not await has_wallet(uid):\n'
                          f'        STATE_DATA.setdefault(uid, {{}})["pending"] = "{mode}"\n'
                          f'        await screen_need_wallet(bot, uid, chat_id, "{mode}")\n'
                          f'        return\n'))

# 5) resume: mint without amount -> amount screen; copy/snipe
e = '''            [Btn("Отмена", "m:main", "cross", "danger")]]))
            return
        await state.set_state(S.buy_mint)'''
assert s.count(e) == 1, "resume anchor"
s = s.replace(e, '''            [Btn("Отмена", "m:main", "cross", "danger")]]))
            return
        if d.get("mint"):
            await show_token_amount(m.bot, uid, chat_id, d["mint"], state)
            return
        await state.set_state(S.buy_mint)''')

f = '''    if pend == "positions":
        await screen_positions(m.bot, uid, chat_id); return'''
assert s.count(f) == 1, "resume tail anchor"
s = s.replace(f, f + '''
    if pend == "copy":
        await screen_copy(m.bot, uid, chat_id); return
    if pend == "snipe":
        await screen_snipe(m.bot, uid, chat_id); return''')

P.write_text(s, encoding='utf-8')
py_compile.compile(str(P), doraise=True)
print('patched, compiles OK')
