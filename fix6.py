p = "tg.py"
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    assert old in s, "нет якоря: " + old[:45]
    s = s.replace(old, new, 1)

rep('''        if "referred_by" not in cols:
            c.execute("ALTER TABLE clients ADD COLUMN referred_by INTEGER")
        c.commit()''',
r'''        if "referred_by" not in cols:
            c.execute("ALTER TABLE clients ADD COLUMN referred_by INTEGER")
        if "ref_earned" not in cols:
            c.execute("ALTER TABLE clients ADD COLUMN ref_earned INTEGER NOT NULL DEFAULT 0")
        if "ref_paid" not in cols:
            c.execute("ALTER TABLE clients ADD COLUMN ref_paid INTEGER NOT NULL DEFAULT 0")
        c.commit()''')

rep("    sos = State()\n", "    sos = State()\n    sell_pct = State()\n")

rep("    MODERATORS.insert(0, ADMIN_ID)",
    '    MODERATORS.insert(0, ADMIN_ID)\n'
    'REF_PCT = float(os.environ.get("REF_PCT", "30"))\n'
    'FEE_PCT = float(os.environ.get("FEE_PCT", "1"))')

rep("# ---------------------------------------------------------------- карта токена",
r'''def credit_ref(seller_uid: int, out_sol: float):
    reward = out_sol * FEE_PCT / 100 * REF_PCT / 100
    if reward <= 0:
        return
    lamports = int(reward * LAMPORTS)
    if lamports < 1000:
        return
    c = _conn()
    try:
        row = c.execute("SELECT referred_by FROM clients WHERE telegram_id = ?",
                        (seller_uid,)).fetchone()
        if not row or not row["referred_by"]:
            return
        ref = row["referred_by"]
        c.execute("UPDATE clients SET ref_earned = COALESCE(ref_earned, 0) + ? WHERE telegram_id = ?",
                  (lamports, ref))
        c.execute("""INSERT INTO audit_log (client_id, action, detail)
                     VALUES ((SELECT id FROM clients WHERE telegram_id = ?), 'ref.accrue', ?)""",
                  (ref, f"{lamports} от {seller_uid}"))
        c.commit()
    finally:
        c.close()

# ---------------------------------------------------------------- карта токена''')

rep('"25 / 50 / 100% по рынку или автоматически: стоп-лосс и тейк-профит "',
    '"25 / 50 / 100% или своей долей — по рынку, либо автоматически: стоп-лосс и тейк-профит "')

rep(r'''"<b>Комиссия</b>\n"''',
r'''"<b>Рефералка</b>\n"
         "С каждого процента комиссии приглашённого тебе идёт часть. Начисленное копится, "
         "заявка на выплату — кнопкой в разделе.\n\n"
         "<b>Комиссия</b>\n"''')

rep('''                     [Btn("25%", "sp:25", "coin", "danger"), Btn("50%", "sp:50", "coin", "danger")],
                     [Btn("100%", "sp:100", "coin", "danger")],''',
'''                     [Btn("25%", "sp:25", "coin", "danger"), Btn("50%", "sp:50", "coin", "danger")],
                     [Btn("100%", "sp:100", "coin", "danger")],
                     [Btn("Своя доля", "sp:x", "set", "primary")],''')

i = s.find('@dp.callback_query(F.data.startswith("sp:"))')
j = s.find('@dp.callback_query(F.data.startswith("cp:"))')
assert i > 0 and j > i
s = s[:i] + r'''async def do_sell(bot: Bot, uid: int, chat_id: int, pct: int):
    pid = STATE_DATA.get(uid, {}).get("pos_id")
    if not pid:
        await screen_main(bot, uid, chat_id, "начни заново")
        return

    def work():
        c = _conn()
        try:
            pos = c.execute("SELECT * FROM positions WHERE id = ? AND status = 'open'", (pid,)).fetchone()
            if pos is None:
                raise LookupError("позиция уже закрыта")
            own(c, uid, pos["wallet_id"])
            if PAPER:
                out, pnl = T.paper_sell(c, cfg, pos["wallet_id"], pos["mint"], pct, SLIP, "manual")
                return "paper", out, pnl
            sig, q, aw = T.sell(c, cfg, pos["wallet_id"], pos["mint"], pct, SLIP)
            return sig, int(q.get("outAmount", 0)) / LAMPORTS, aw
        finally:
            c.close()
    try:
        sig, out, extra = await asyncio.to_thread(work)
    except Exception as e:
        await render(bot, chat_id, uid,
                     f"{em('cross','❌')} <b>Продажа не прошла</b>\n<code>{str(e)[:180]}</code>", kb_back())
        return

    if out:
        await asyncio.to_thread(credit_ref, uid, out)
    if sig == "paper":
        note = f"{em('check','✅')} <b>Продано {pct}%</b>\n{sol_str(out)} SOL · {extra:+.2f}%"
    else:
        note = (f"{em('check','✅')} <b>Продано {pct}%</b>\n"
                f"<a href=\"https://solscan.io/tx/{sig}\">транзакция</a>")
    STATE_DATA.get(uid, {}).pop("pos_id", None)
    await screen_main(bot, uid, chat_id, note)


@dp.callback_query(F.data.startswith("sp:"))
async def cb_sell_pct(cb: CallbackQuery, state: FSMContext):
    uid = cb.from_user.id
    if cb.data == "sp:x":
        await cb.answer()
        await state.set_state(S.sell_pct)
        await render(cb.bot, cb.message.chat.id, uid,
                     f"{em('set','⚙️')} <b>Своя доля</b>\n{DIV}\n"
                     "Сколько процентов позиции продать? От 1 до 100.", kb_cancel())
        return
    await cb.answer("продаю…")
    await do_sell(cb.bot, uid, cb.message.chat.id, int(cb.data[3:]))


@dp.message(S.sell_pct, ~F.text.startswith("/"))
async def st_sell_pct(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    raw = (m.text or "").replace(",", ".").replace("%", "").strip()
    try:
        pct = int(float(raw))
    except ValueError:
        await render(m.bot, m.chat.id, m.from_user.id,
                     f"{em('cross','❌')} Нужно число от 1 до 100.", kb_cancel())
        return
    if not 1 <= pct <= 100:
        await render(m.bot, m.chat.id, m.from_user.id,
                     f"{em('cross','❌')} Нужно число от 1 до 100.", kb_cancel())
        return
    await state.clear()
    await do_sell(m.bot, m.from_user.id, m.chat.id, pct)


''' + s[j:]

i = s.find("async def screen_referral(")
j = s.find("GUIDE = (")
assert i > 0 and j > i
s = s[:i] + r'''async def screen_referral(bot: Bot, uid: int, chat_id: int, note: str = ""):
    def work():
        c = _conn()
        try:
            n = c.execute("SELECT COUNT(*) n FROM clients WHERE referred_by = ?", (uid,)).fetchone()["n"]
            me = c.execute("""SELECT COALESCE(ref_earned, 0) e, COALESCE(ref_paid, 0) p
                              FROM clients WHERE telegram_id = ?""", (uid,)).fetchone()
            return n, (me["e"] if me else 0), (me["p"] if me else 0)
        finally:
            c.close()
    n, earned, paid = await asyncio.to_thread(work)
    due = max(0, earned - paid)
    link = f"https://t.me/{BOT_USER}?start=ref_{uid}"
    text = (f"{em('star','⭐️')} <b>Рефералка</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + f"<i>С каждого процента комиссии приглашённого тебе идёт {REF_PCT:g}%. "
            "Начисление идёт с продаж, покупки бесплатны.</i>\n"
            f"{DIV}\n"
            f"приглашено: <b>{n}</b>\n"
            f"начислено: <b>{sol_str(earned / LAMPORTS)} SOL</b>\n"
            f"выплачено: <b>{sol_str(paid / LAMPORTS)} SOL</b>\n"
            f"к выплате: <b>{sol_str(due / LAMPORTS)} SOL</b>\n\n"
            f"<code>{link}</code>")
    rows = [[Btn("Поделиться", url=f"https://t.me/share/url?url={link}")],
            [Btn("Запросить выплату", "ref:pay", "coin", "success")],
            [Btn("Меню", "m:main", "home", "primary")]]
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data == "ref:pay")
async def cb_ref_pay(cb: CallbackQuery):
    uid = cb.from_user.id

    def work():
        c = _conn()
        try:
            me = c.execute("""SELECT COALESCE(ref_earned, 0) e, COALESCE(ref_paid, 0) p
                              FROM clients WHERE telegram_id = ?""", (uid,)).fetchone()
            return max(0, (me["e"] if me else 0) - (me["p"] if me else 0))
        finally:
            c.close()
    due = await asyncio.to_thread(work)
    if due < 1000:
        await cb.answer("нечего выводить")
        return
    await cb.answer("заявка отправлена")
    body = (f"{em('coin','🪙')} <b>Заявка на выплату</b>\n{DIV}\n"
            f"клиент: <code>{uid}</code>\nсумма: <b>{sol_str(due / LAMPORTS)} SOL</b>")
    for mid in MODERATORS:
        await _safe_send(cb.bot, mid, body)
    await screen_referral(cb.bot, uid, cb.message.chat.id, "заявка отправлена модераторам")


''' + s[j:]

rep('@dp.message(Command("stats"))',
r'''@dp.message(Command("payref"))
async def cmd_payref(m: Message):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    if len(parts) < 2 or not parts[1].isdigit():
        await m.answer("формат: /payref <telegram_id>")
        return
    uid = int(parts[1])

    def work():
        c = _conn()
        try:
            me = c.execute("""SELECT id, COALESCE(ref_earned, 0) e, COALESCE(ref_paid, 0) p
                              FROM clients WHERE telegram_id = ?""", (uid,)).fetchone()
            if not me:
                return None
            due = max(0, me["e"] - me["p"])
            c.execute("UPDATE clients SET ref_paid = ? WHERE id = ?", (me["e"], me["id"]))
            c.commit()
            return due
        finally:
            c.close()
    due = await asyncio.to_thread(work)
    if due is None:
        await m.answer("клиент не найден")
        return
    await m.answer(f"выплачено {sol_str(due / LAMPORTS)} SOL")
    await _safe_send(m.bot, uid, f"{em('check','✅')} выплата {sol_str(due / LAMPORTS)} SOL отмечена")


@dp.message(Command("stats"))''')

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
