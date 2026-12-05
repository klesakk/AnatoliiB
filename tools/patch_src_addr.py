import pathlib

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

# 1) сигнатура и вставка source_addr
old = '''async def _buy_ton(bot, cfg, uid: int, mint: str, nano: int, tag: str,
                   liq: float = 0.0, dex: str = "") -> None:'''
assert s.count(old) == 1, "buy sig"
s = s.replace(old, '''async def _buy_ton(bot, cfg, uid: int, mint: str, nano: int, tag: str,
                   liq: float = 0.0, dex: str = "", src: str = "") -> None:''')

old = '''                " spent_lamports, spent_start, status, source)"
                " VALUES (?,?,?,?,?,?,'open',?)",
                (w["id"], mint, got, got, amt, amt, tag))'''
assert s.count(old) == 1, "insert"
s = s.replace(old, '''                " spent_lamports, spent_start, status, source, source_addr)"
                " VALUES (?,?,?,?,?,?,'open',?,?)",
                (w["id"], mint, got, got, amt, amt, tag, src))''')

# 2) copy_loop переписываем целиком — до конца файла
i = s.index("async def copy_loop(bot, cfg, slip: int):")
s = s[:i] + '''async def copy_loop(bot, cfg, slip: int):
    while True:
        try:
            data = await asyncio.to_thread(_load, COPY)
            for k, v in list(data.items()):
                uid = int(k)
                pct = max(1, int(v.get("pct", 5)))
                for it in _copy_items(v):
                    if not it["on"]:
                        continue
                    target = it["t"]
                    key = "%d:%s" % (uid, target)
                    saved = await asyncio.to_thread(_cur_all)
                    st = saved.get(key) or {}
                    if not st:
                        old = saved.get(str(uid)) or {}
                        if (old.get("target") or "") == target:
                            st = old
                    cur = {"lt": int(st.get("lt") or 0)}
                    seen = set(st.get("seen") or [])
                    first = not seen and not cur["lt"]
                    mints = await _ton_buys(target, seen, cur)
                    await asyncio.to_thread(_cur_put, key, target, cur, seen)
                    print("copy", target[:8], len(mints), flush=True)
                    if first:
                        await _say(bot, uid, ("👀 слежу за <code>%s…</code>" + chr(10)
                                              + "<i>в истории %d покупок, жду следующую</i>")
                                   % (target[:8], len(mints)))
                        continue
                    if not mints:
                        continue

                    def size():
                        c = db.connect(cfg.db_path)
                        try:
                            cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
                            if not cl:
                                return 0
                            w = _first_ton(c, cl["id"])
                            if not w:
                                return 0
                            bal = _bal_cached(w["id"], w["address"])
                            res = min(RESERVE, bal // 4)
                            amt = int(max(0, bal - res) * pct / 100)
                            print("copy size", uid, "bal", bal, "res", res, "pct", pct,
                                  "amt", amt, flush=True)
                            return max(0, min(amt, _max_pos(c, cl["id"])))
                        finally:
                            c.close()

                    try:
                        amt = await asyncio.to_thread(size)
                    except Exception:
                        continue
                    if amt < 1_000_000:
                        print("copy skip amt", amt, flush=True)
                        continue
                    for mint in mints[:3]:
                        await _buy_ton(bot, cfg, uid, mint, amt, "копия", src=target)
        except Exception as e:
            print("copy loop:", e)
        await asyncio.sleep(3 + random.random())
'''

P.write_text(s, encoding="utf-8")
print("engines ok")

# 3) tg.py: миграция, выборка, адрес в карточке
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    if "token_decimals" not in cp:
        c.execute("ALTER TABLE positions ADD COLUMN token_decimals INTEGER")'''
assert s.count(old) == 1, "migrate"
s = s.replace(old, '''    if "token_decimals" not in cp:
        c.execute("ALTER TABLE positions ADD COLUMN token_decimals INTEGER")
    if "source_addr" not in cp:
        c.execute("ALTER TABLE positions ADD COLUMN source_addr TEXT")''')

old = '''            r = c.execute("SELECT id, mint, amount_raw, entry_price, spent_lamports,"
                          " source FROM positions"'''
assert s.count(old) == 1, "select"
s = s.replace(old, '''            r = c.execute("SELECT id, mint, amount_raw, entry_price, spent_lamports,"
                          " source, source_addr FROM positions"''')

old = '''           f"<i>{_lead}</i>\\n")'''
assert s.count(old) == 1, "cap"
s = s.replace(old, '''           f"<i>{_lead}</i>\\n")
    _sa = ((pos.get("source_addr") if pos else "") or "")
    if _src == "копия" and _sa:
        cap += f"источник <code>{short(_sa, 6)}</code>\\n"''')

P.write_text(s, encoding="utf-8")
print("tg ok")
