"""Symbol cache + warm prices for the positions list."""
t = "/opt/pumprdr/tg.py"
s = open(t).read()

a = "_FXC: dict = {}"
assert s.count(a) == 1, ("fxc", s.count(a))
s = s.replace(a, '''_FXC: dict = {}
_SYM: dict = {}
_PW_ON = [False]


async def _pnl_warm():
    """Keep list prices and symbols warm for open positions."""
    await asyncio.sleep(4)
    while True:
        try:
            def _rows():
                c = _conn()
                try:
                    return [dict(r) for r in c.execute(
                        "SELECT * FROM positions WHERE status = 'open'"
                        " ORDER BY id DESC LIMIT 24")]
                finally:
                    c.close()
            rows = await asyncio.to_thread(_rows)
            for p in rows:
                h = _PNLC.get(p["id"])
                if h and time.time() - h[0] < 90:
                    continue
                try:
                    cur = float(await asyncio.to_thread(Pos.current_price_ton, p) or 0)
                    ent = float(p["entry_price"] or 0)
                    if not ent:
                        ent = float(await asyncio.to_thread(
                            Pos.entry_price, p["spent_lamports"], p["amount_raw"],
                            p["token_decimals"] or 9) or 0)
                    if cur and ent:
                        dd = (cur - ent) / ent * 100
                        _PNLC[p["id"]] = (time.time(), " %s%.0f%%"
                                          % ("+" if dd >= 0 else "", dd), dd)
                except Exception:
                    pass
            for p in rows:
                m = p["mint"]
                if m in _SYM:
                    continue
                _SYM[m] = ""
                try:
                    _h = _FXC.get(m)
                    d = _h[1] if _h else (await asyncio.to_thread(TI.fetch, m) or {})
                    bt = ((d.get("pair") or {}).get("baseToken") or {})
                    nm = (bt.get("symbol") or d.get("symbol") or d.get("name") or "").strip()
                    if nm:
                        _SYM[m] = nm[:14]
                except Exception:
                    pass
        except Exception:
            pass
        await asyncio.sleep(20)''')

a = '''async def screen_positions(bot: Bot, uid: int, chat_id: int, page: int = 0):'''
assert s.count(a) == 1, ("scr", s.count(a))
s = s.replace(a, a + '''
    if not _PW_ON[0]:
        _PW_ON[0] = True
        asyncio.create_task(_pnl_warm())''')

a = '''            kb2.append([Btn("#%d %s · %s%s" % (p["id"], short(p["mint"], 4), pnl or "—", _dt),'''
assert s.count(a) == 1, ("row", s.count(a))
s = s.replace(a, '''            kb2.append([Btn("#%d %s · %s%s" % (
                p["id"], (_SYM.get(p["mint"]) or short(p["mint"], 4))[:12], pnl or "—", _dt),''')
open(t, "w").write(s)
print("tg ok")
