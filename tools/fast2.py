import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)

r('    text = i18n.localize(CUR["v"], text)', '    # локализация уже выполнена обёрткой render')

a = '''    _vals = []
    _need = False'''
i = s.index(a)
end = "                 InlineKeyboardMarkup(inline_keyboard=_k))"
j = s.index(end, i) + len(end)
s = s[:i] + '''    _vals = []
    _need = False
    for p in part:
        hit = _PNLC.get(p["id"])
        if hit and time.time() - hit[0] < 45:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, hit[1], hit[2]))
        else:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, "", 0.0))
            _need = True

    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))

    if _need:
        async def _bgp():
            try:
                _v2 = await asyncio.to_thread(_calc, part)
                _o2, _k2 = _paint(_v2)
                await render(bot, chat_id, uid, "\\n".join(_o2) + _tail,
                             InlineKeyboardMarkup(inline_keyboard=_k2))
            except Exception:
                pass
        asyncio.create_task(_bgp())''' + s[j:]

start = '''    lines = [f"{em('sell', '🔴')} <b>Продажа</b>", DIV, "<i>выбери позицию</i>", DIV]'''
i = s.index(start)
end = "InlineKeyboardMarkup(inline_keyboard=buttons))"
j = s.index(end, i) + len(end)
s = s[:i] + '''    lines = [f"{em('sell', '🔴')} <b>Продажа</b>", DIV, "<i>выбери позицию</i>", DIV]
    buttons = []

    def _pnls():
        from concurrent.futures import ThreadPoolExecutor
        def one(r):
            try:
                v = Pos.current_value(rpc, r)
                base = r["spent_lamports"] / LAMPORTS
                return (v - base) / base * 100 if base else 0.0
            except Exception:
                return None
        with ThreadPoolExecutor(6) as ex:
            return list(ex.map(one, rows))

    def _draw(pnls):
        _l = [f"{em('sell', '🔴')} <b>Продажа</b>", DIV, "<i>выбери позицию</i>", DIV]
        _b = []
        for r, pnl in zip(rows, pnls):
            if pnl is None:
                _l.append(f"#{r['id']} <code>{short(r['mint'], 6)}</code>")
            else:
                _l.append(f"#{r['id']} <code>{short(r['mint'], 6)}</code> · <b>{pnl:+.2f}%</b>")
            _b.append([Btn(f"#{r['id']} {short(r['mint'], 4)}", f"p:{r['id']}", "sell", "danger")])
        _b.append([Btn("Меню", "m:main", "home", "primary")])
        return "\\n".join(_l), InlineKeyboardMarkup(inline_keyboard=_b)

    _t0, _k0 = _draw([None] * len(rows))
    await render(bot, chat_id, uid, _t0, _k0)

    async def _bgs():
        try:
            _p2 = await asyncio.to_thread(_pnls)
            _t2, _k2 = _draw(_p2)
            await render(bot, chat_id, uid, _t2, _k2)
        except Exception:
            pass
    asyncio.create_task(_bgs())''' + s[j:]

h = 'async def show_card(bot: Bot, uid: int, chat_id: int, mint: str):'
assert s.count(h) == 1
s = s.replace(h, '''_INFO_C: dict = {}


def _info_cached(mint: str):
    hit = _INFO_C.get(mint)
    if hit and time.time() - hit[0] < 10:
        return hit[1]
    v = TI.fetch(mint)
    if len(_INFO_C) > 300:
        _INFO_C.clear()
    _INFO_C[mint] = (time.time(), v)
    return v


''' + h, 1)
i = s.index(h)
k = s.index("        info = await asyncio.to_thread(TI.fetch, mint)", i)
s = s[:k] + "        info = await asyncio.to_thread(_info_cached, mint)" + s[k + len("        info = await asyncio.to_thread(TI.fetch, mint)"):]
p.write_text(s, encoding="utf-8")
print("tg ok")

e = pathlib.Path("services/engines.py"); g = e.read_text(encoding="utf-8")
a = '''def _same_addr(a, b) -> bool:'''
assert g.count(a) == 1
g = g.replace(a, '''def _gates(cfg, uid: int, mint: str):
    c = db.connect(cfg.db_path)
    try:
        cl = c.execute("SELECT id FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        if not cl:
            return False, 0
        ho = c.execute("SELECT 1 FROM positions WHERE status = 'open' AND mint = ?"
                       " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)"
                       " LIMIT 1", (mint, cl["id"])).fetchone()
        oc = c.execute("SELECT COUNT(*) FROM positions WHERE status = 'open'"
                       " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)",
                       (cl["id"],)).fetchone()[0]
        return bool(ho), int(oc or 0)
    finally:
        c.close()


''' + a, 1)
b = '''                            if await asyncio.to_thread(_has_open, cfg, uid, mint):
                                continue
                            _cap = int(u.get("max_open") or 0)
                            if _cap and await asyncio.to_thread(_open_count, cfg, uid) >= _cap:
                                continue'''
assert g.count(b) == 1
g = g.replace(b, '''                            _ho, _oc = await asyncio.to_thread(_gates, cfg, uid, mint)
                            if _ho:
                                continue
                            _cap = int(u.get("max_open") or 0)
                            if _cap and _oc >= _cap:
                                continue''', 1)
g = g.replace("        await asyncio.sleep(6 + random.random())", "        await asyncio.sleep(4 + random.random())", 1)
g = g.replace("        await asyncio.sleep(5 + random.random())", "        await asyncio.sleep(4 + random.random())", 1)
e.write_text(g, encoding="utf-8")
print("eng ok")
