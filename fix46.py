# -*- coding: utf-8 -*-
import pathlib, py_compile

P = pathlib.Path('/opt/pumprdr/tg.py')
s = P.read_text(encoding='utf-8')
if '# == GUEST2 ==' in s:
    print('already patched'); raise SystemExit

s = s.replace('''            "balance": "баланса", "positions": "позиций"}.get(mode, "сделок")''',
              '''            "balance": "баланса", "positions": "позиций",
            "copy": "копитрейдинга", "snipe": "снайпов"}.get(mode, "сделок")''')

a = 'class S(StatesGroup):\n    imp = State()\n'
assert s.count(a) == 1, "state anchor"
s = s.replace(a, a + '    search = State()\n')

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

i0 = s.index(START)
i1 = s.index(END) + len(END)
s = s[:i0] + '    await show_token_amount(m.bot, uid, chat_id, mint, state)\n' + s[i1:]

# m:search block by boundaries
k = s.index('@dp.callback_query(F.data == "m:search")')
k2 = s.index('\n\n', k)
OLD = s[k:k2]

C2 = '''@dp.callback_query(F.data == "m:search")
async def cb_search(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await state.set_state(S.search)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('bolt', '⚡️')} <b>Поиск токена</b>\\n{DIV}\\n"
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
                     f"{em('
