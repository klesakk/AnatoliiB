from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")

a0 = "_METRICS: dict = {}\n"
assert s.count(a0) == 1
s = s.replace(a0, a0 + "_PNLC: dict = {}\n")

A = '''    rows = await asyncio.to_thread(work)
    lines = [f"{em('pos','\U0001F4CA')} <b>\u041f\u043e\u0437\u0438\u0446\u0438\u0438</b> · {len(rows)}", DIV]
'''
B = '''    kb.append([Btn("\u0418\u0441\u0442\u043e\u0440\u0438\u044f", "m:hist", "hist", "primary")])
    kb.append([Btn("\u041c\u0435\u043d\u044e", "m:main", "home")])
    await render(bot, chat_id, uid, "\\n".join(lines) + "\\n\\n<i>\u043d\u0430\u0436\u043c\u0438 \u043d\u0430 \u043f\u043e\u0437\u0438\u0446\u0438\u044e, \u0447\u0442\u043e\u0431\u044b \u043f\u0440\u043e\u0434\u0430\u0442\u044c</i>",
                 InlineKeyboardMarkup(inline_keyboard=kb))
'''
assert s.count(A) == 1, s.count(A)
assert s.count(B) == 1, s.count(B)

NEW = '''    rows = await asyncio.to_thread(work)
    lines = [f"{em('pos','\U0001F4CA')} <b>\u041f\u043e\u0437\u0438\u0446\u0438\u0438</b> · {len(rows)}", DIV]
    if not rows:
        lines.append("<i>\u043e\u0442\u043a\u0440\u044b\u0442\u044b\u0445 \u043f\u043e\u0437\u0438\u0446\u0438\u0439 \u043d\u0435\u0442</i>")
        await render(bot, chat_id, uid, "\\n".join(lines), kb_back())
        return
    _u = unit_of(chain_of(uid))
    try:
        _usd = float(await asyncio.to_thread(ton.price_usd)) or 0.0
    except Exception:
        _usd = 0.0

    def _calc():
        from concurrent.futures import ThreadPoolExecutor

        def one(p):
            spent = (p["spent_lamports"] or 0) / LAMPORTS
            hit = _PNLC.get(p["id"])
            if hit and time.time() - hit[0] < 45:
                return spent, hit[1], hit[2]
            try:
                cur = 0.0
                try:
                    snap = TI.snapshot(p["mint"])
                    cur = snap.get("price") or 0
                except Exception:
                    cur = 0.0
                if not cur:
                    try:
                        _pt = Pos.current_price_ton(p)
                    except Exception:
                        _pt = 0.0
                    if _pt > 0 and _usd:
                        cur = _pt * _usd
                ent = float(p["entry_price"] or 0)
                if not ent:
                    ent = Pos.entry_price(p["spent_lamports"], p["amount_raw"],
                                          p["token_decimals"] or 9) or 0
                cur_ton = (cur / _usd) if _usd else 0
                if cur_ton and ent:
                    dd = (cur_ton - ent) / ent * 100
                    pnl = " %s%.0f%%" % ("+" if dd >= 0 else "", dd)
                    _PNLC[p["id"]] = (time.time(), pnl, dd)
                    return spent, pnl, dd
            except Exception:
                pass
            return spent, "", 0.0

        with ThreadPoolExecutor(6) as ex:
            return list(ex.map(one, rows[:8]))

    def _paint(vals):
        out = [f"{em('pos','\U0001F4CA')} <b>\u041f\u043e\u0437\u0438\u0446\u0438\u0438</b> · {len(rows)}", DIV]
        kb2 = []
        tsp = tval = 0.0
        for p, (spent, pnl, dd) in zip(rows[:8], vals):
            if pnl:
                tsp += spent
                tval += spent * (1 + dd / 100)
            _dlt = spent * dd / 100
            _dt = (" · %s%s" % ("+" if _dlt >= 0 else "\u2212", sol_str(abs(_dlt)))) if pnl else ""
            kb2.append([Btn("#%d %s · %s%s" % (p["id"], short(p["mint"], 4), pnl or "\u2014", _dt),
                            "p:%d" % p["id"], "coin", "primary")])
        if tsp:
            tp = (tval - tsp) / tsp * 100
            out.insert(2, "\u0432\u043b\u043e\u0436\u0435\u043d\u043e <b>%s %s</b> · PnL <b>%+.1f%%</b>"
                       % (sol_str(tsp), _u, tp))
        kb2.append([Btn("\u041e\u0431\u043d\u043e\u0432\u0438\u0442\u044c", "m:pos", "set", "primary")])
        kb2.append([Btn("\u0418\u0441\u0442\u043e\u0440\u0438\u044f", "m:hist", "hist", "primary")])
        kb2.append([Btn("\u041c\u0435\u043d\u044e", "m:main", "home")])
        return out, kb2

    _tail = "\\n\\n<i>\u043d\u0430\u0436\u043c\u0438 \u043d\u0430 \u043f\u043e\u0437\u0438\u0446\u0438\u044e, \u0447\u0442\u043e\u0431\u044b \u043f\u0440\u043e\u0434\u0430\u0442\u044c</i>"
    _vals = []
    _need = False
    for p in rows[:8]:
        hit = _PNLC.get(p["id"])
        if hit and time.time() - hit[0] < 45:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, hit[1], hit[2]))
        else:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, "", 0.0))
            _need = True

    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))
    if not _need:
        return
    try:
        _vals = await asyncio.to_thread(_calc)
    except Exception:
        return
    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))
'''
i = s.index(A)
j = s.index(B) + len(B)
s = s[:i] + NEW + s[j:]
p.write_text(s, encoding="utf-8")
print("ok")
