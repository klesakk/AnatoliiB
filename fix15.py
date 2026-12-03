p = "tg.py"
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    assert old in s, "нет якоря: " + old[:45]
    s = s.replace(old, new, 1)

rep("    sell_pct = State()\n", "    sell_pct = State()\n    snipe_amt = State()\n")

i = s.find("async def screen_snipe(")
j = s.find("async def screen_referral(")
assert i > 0 and j > i
s = s[:i] + r'''async def screen_snipe(bot: Bot, uid: int, chat_id: int, note: str = ""):
    c = snipe_cfg(uid)
    text = (f"{em('rocket','🚀')} <b>Снайпы</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + "<i>Бот слушает свежие минты и покупает сам, если минт проходит фильтры "
            "и проверку прав. Заходить стоит в первые минуты, дальше цена улетает.</i>\n"
            f"{DIV}\n"
            f"статус: <b>{'включено' if c['on'] else 'выключено'}</b>\n"
            f"фильтр ликвидности: <b>≥ ${c['min_liq']}</b>\n"
            f"сумма входа: <b>{sol_str(c['amount'] / LAMPORTS)} SOL</b>\n"
            f"{DIV}\n"
            "<i>Фильтр — это глубина пула: ниже $5K двигаешь цену сам, выше $50K уже поздно. "
            "Сумма — сколько тратить на вход.</i>")
    rows = [[Btn("Выключить" if c["on"] else "Включить",
                 "snipe:off" if c["on"] else "snipe:on",
                 "cross" if c["on"] else "check", "danger" if c["on"] else "success")],
            [Btn("≥ $5K", "snipe:liq:5000", "coin"),
             Btn("≥ $15K", "snipe:liq:15000", "coin"),
             Btn("≥ $50K", "snipe:liq:50000", "coin")],
            [Btn("0.005", "snipe:amt:5000000", "coin"),
             Btn("0.01", "snipe:amt:10000000", "coin"),
             Btn("0.02", "snipe:amt:20000000", "coin")],
            [Btn("Своя сумма", "snipe:x", "set", "primary")],
            [Btn("Меню", "m:main", "home", "primary")]]
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data == "snipe:x")
async def cb_snipe_custom(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(S.snipe_amt)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('set','⚙️')} <b>Своя сумма входа</b>\n{DIV}\n"
                 "Сколько SOL тратить на один снайп? От 0.001 до 10.\n"
                 "<i>Держи в рамках лимита на сделку.</i>", kb_cancel())


@dp.message(S.snipe_amt, ~F.text.startswith("/"))
async def st_snipe_amt(m: Message, state: FSMContext):
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        await m.delete()
    except Exception:
        pass
    raw = (m.text or "").replace(",", ".").strip()
    try:
        val = float(raw)
    except ValueError:
        await render(m.bot, chat_id, uid,
                     f"{em('cross','❌')} Нужно число, например <code>0.015</code>.", kb_cancel())
        return
    if not 0.001 <= val <= 10:
        await render(m.bot, chat_id, uid,
                     f"{em('cross','❌')} Допустимо от 0.001 до 10 SOL.", kb_cancel())
        return
    data = _load_json(SNIPE_PATH)
    data[str(uid)] = {**snipe_cfg(uid), "amount": int(val * LAMPORTS)}
    _save_json(SNIPE_PATH, data)
    await state.clear()
    await screen_snipe(m.bot, uid, chat_id, f"{em('check','✅')} сумма: {sol_str(val)} SOL")


''' + s[j:]

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
