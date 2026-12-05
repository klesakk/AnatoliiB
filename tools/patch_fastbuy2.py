from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")
if "_await_fill" in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''                _have = 0
                for _ in range(14):
                    try:
                        _have = TT.token_balance(_w["address"], mint)
                    except Exception:
                        _have = 0
                    if _have > 0:
                        break
                    time.sleep(0.7)
                if _have <= 0:
                    c.execute("DELETE FROM positions WHERE id = ? AND status = 'pending'", (_pid,))
                    c.commit()
                    return "ton:" + (r.get("hash") or r["wallet"]), int(r["out_raw"]), None''',
    '''                _have = 0
                for _ in range(3):
                    try:
                        _have = TT.token_balance(_w["address"], mint)
                    except Exception:
                        _have = 0
                    if _have > 0:
                        break
                    time.sleep(0.4)
                if _have <= 0:
                    return ("ton:" + (r.get("hash") or r["wallet"]),
                            int(r.get("out_raw") or 0), -_pid)''', "fast poll")

sub('''@dp.callback_query(F.data == "buy:go")
async def cb_buy_go(cb: CallbackQuery, state: FSMContext):''',
    '''async def _await_fill(bot, uid: int, chat_id: int, wid: int, mint: str, pid: int,
                      lamports: int):
    def work():
        c = _conn()
        try:
            w = c.execute("SELECT address FROM wallets WHERE id = ?", (wid,)).fetchone()
            addr = w["address"]
            for _ in range(38):
                try:
                    have = TT.token_balance(addr, mint)
                except Exception:
                    have = 0
                if have > 0:
                    try:
                        dec = int(TT.token_meta(mint).get("decimals") or 9)
                    except Exception:
                        dec = 9
                    ep = Pos.entry_price(int(lamports), have, dec)
                    c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?,"
                              " spent_start = ?, entry_price = ?, token_decimals = ?,"
                              " status = 'open' WHERE id = ?",
                              (have, have, int(lamports), ep, dec, pid))
                    c.commit()
                    return have
                time.sleep(0.8)
            c.execute("DELETE FROM positions WHERE id = ? AND status = 'pending'", (pid,))
            c.commit()
            return 0
        finally:
            c.close()
    got = await asyncio.to_thread(work)
    if got > 0:
        STATE_DATA.setdefault(uid, {})["pos_id"] = pid
        _p, _c, _k = await ton_pos_card(uid, pid)
        if _p:
            await render(bot, chat_id, uid, _c, _k, img=_p)
        else:
            await render(bot, chat_id, uid, _c, _k)
    else:
        await _safe_send(bot, chat_id,
                         "\\u0442\\u043e\\u043a\\u0435\\u043d\\u044b \\u043d\\u0435 \\u043f\\u0440\\u0438\\u0448\\u043b\\u0438 \\u0437\\u0430 30 \\u0441, "
                         "\\u043f\\u043e\\u0437\\u0438\\u0446\\u0438\\u044f \\u043d\\u0435 \\u043e\\u0442\\u043a\\u0440\\u044b\\u0442\\u0430")


@dp.callback_query(F.data == "buy:go")
async def cb_buy_go(cb: CallbackQuery, state: FSMContext):''', "await_fill")

sub('''    if tchain == "ton" and not pid:''',
    '''    if tchain == "ton" and pid and pid < 0:
        STATE_DATA.setdefault(uid, {})["pos_id"] = -pid
        await render(cb.bot, chat_id, uid,
                     f"{em('check', '\\u2705')} <b>\\u041e\\u0442\\u043f\\u0440\\u0430\\u0432\\u043b\\u0435\\u043d\\u043e</b>\\n"
                     f"<code>{mint}</code>\\n{DIV}\\n"
                     f"\\u043f\\u043e\\u0442\\u0440\\u0430\\u0447\\u0435\\u043d\\u043e: <b>{sol_str(lamports / LAMPORTS)} TON</b>\\n"
                     f"<a href=\\"{_tx_url(sig)}\\">\\u0442\\u0440\\u0430\\u043d\\u0437\\u0430\\u043a\\u0446\\u0438\\u044f</a>\\n{DIV}\\n"
                     "<i>\\u0436\\u0434\\u0443 \\u0437\\u0430\\u0447\\u0438\\u0441\\u043b\\u0435\\u043d\\u0438\\u044f \\u0442\\u043e\\u043a\\u0435\\u043d\\u043e\\u0432, "
                     "\\u043a\\u0430\\u0440\\u0442\\u043e\\u0447\\u043a\\u0430 \\u043e\\u0442\\u043a\\u0440\\u043e\\u0435\\u0442\\u0441\\u044f \\u0441\\u0430\\u043c\\u0430</i>",
                     kb_back())
        asyncio.create_task(_await_fill(cb.bot, uid, chat_id, wid, mint, -pid, lamports))
        return
    if tchain == "ton" and not pid:''', "pending card")

p.write_text(s, encoding="utf-8")
print("ok")
