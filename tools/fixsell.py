import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
a = """    def _pnls():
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
"""
b = """    def _pnls():
        from concurrent.futures import ThreadPoolExecutor
        def one(r):
            try:
                cur = Pos.current_price_ton(r)
                ent = float(r["entry_price"] or 0)
                if not ent:
                    ent = Pos.entry_price(r["spent_lamports"], r["amount_raw"],
                                          r["token_decimals"] or 9) or 0
                if cur > 0 and ent:
                    return (cur - ent) / ent * 100
                return None
            except Exception:
                return None
        with ThreadPoolExecutor(6) as ex:
            return list(ex.map(one, rows))
"""
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b, 1)
c = """    _t0, _k0 = _draw([None] * len(rows))
    await render(bot, chat_id, uid, _t0, _k0)

    async def _bgs():
        try:
            _p2 = await asyncio.to_thread(_pnls)
            _t2, _k2 = _draw(_p2)
            await render(bot, chat_id, uid, _t2, _k2)
        except Exception:
            pass
    asyncio.create_task(_bgs())
"""
d = """    try:
        _p0 = await asyncio.to_thread(_pnls)
    except Exception:
        _p0 = [None] * len(rows)
    _t0, _k0 = _draw(_p0)
    await render(bot, chat_id, uid, _t0, _k0)
"""
assert s.count(c) == 1, s.count(c)
p.write_text(s.replace(c, d, 1), encoding="utf-8")
print("ok")
