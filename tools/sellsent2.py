"""Add the instant sell placeholder card."""
p = "tg.py"
g = open(p, encoding="utf-8").read()

HELP = r'''
def _pre_sell(pct: int, h: str) -> str:
    """Placeholder card shown the moment the sell tx is broadcast."""
    return (f"{em('check','✅')} <b>Продано {pct}%</b>\n{DIV}\n"
            "получено: <b>—</b>\n"
            f"<a href=\"{_tx_url('ton:' + h)}\">транзакция</a>\n{DIV}\n"
            "<i>жду зачисления…</i>")


'''

BLOCK = r'''
    _loop = asyncio.get_running_loop()

    def _on_sent(h):
        async def _go():
            try:
                await render(bot, chat_id, uid, _pre_sell(pct, h))
            except Exception:
                pass
        asyncio.run_coroutine_threadsafe(_go(), _loop)

'''

d = "async def do_sell(bot: Bot, uid: int, chat_id: int, pct: int, pid: int | None = None):"
assert g.count(d) == 1, ("def", g.count(d))
g = g.replace(d, HELP + d)

a = "    _err = None\n    for _try in range(2):"
assert g.count(a) == 1, ("loop", g.count(a))
g = g.replace(a, BLOCK + a)

c = 'TT.sell_pct(c, cfg, pos["wallet_id"], pos["mint"], pct, slip)'
assert g.count(c) == 1, ("call", g.count(c))
g = g.replace(c, c.replace("slip)", "slip, on_sent=_on_sent)"))

compile(g, p, "exec")
open(p, "w", encoding="utf-8").write(g)
print("OK")
