"""Fire a callback with the tx hash right after broadcast, before polling."""
p = "services/ton_trading.py"
s = open(p).read()


def sub1(old, new, tag):
    global s
    assert s.count(old) == 1, (tag, s.count(old))
    s = s.replace(old, new)


sub1("def sell_pct(conn, cfg, wallet_id, mint, pct, slip_bps=SLIP_BPS):",
     "def sell_pct(conn, cfg, wallet_id, mint, pct, slip_bps=SLIP_BPS, on_sent=None):", "sig_pct")
sub1("def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS):",
     "def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS, on_sent=None):", "sig_sell")
sub1("def sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps=300):",
     "def sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps=300, on_sent=None):", "sig_dd")
sub1("def sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps=300):",
     "def sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps=300, on_sent=None):", "sig_omni")

a = "sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)"
assert s.count(a) == 3, ("dd", s.count(a))
s = s.replace(a, "sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps, on_sent)")
b = "sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)"
assert s.count(b) == 3, ("omni", s.count(b))
s = s.replace(b, "sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps, on_sent)")
sub1("return sell(conn, cfg, wallet_id, mint, amount, slip_bps)",
     "return sell(conn, cfg, wallet_id, mint, amount, slip_bps, on_sent)", "fwd")

o = "    filled = 0\n    cur = before\n    t0 = int(time.time()) - 1"
assert s.count(o) == 2, ("hook", s.count(o))
n = ("    filled = 0\n    cur = before\n"
     "    if on_sent:\n        try:\n            on_sent(h)\n        except Exception:\n            pass\n"
     "    t0 = int(time.time()) - 1")
s = s.replace(o, n)
compile(s, p, "exec")
open(p, "w").write(s)

p = "tg.py"
g = open(p).read()
o = "    _err = None\n    for _try in range(2):"
assert g.count(o) == 1, ("loop", g.count(o))
n = ("    _loop = asyncio.get_running_loop()\n\n"
     "    def _on_sent(h):\n"
     "        async def _go():\n"
     "            try:\n"
     "                await render(bot, chat_id, uid,\n"
     "                             f\"{em('check','✅')} <b>Продано {pct}%</b>\\n{DIV}\\n\"\n"
     "                             f\"получено: <b>—</b>\\n\"\n"
     "                             f\"<a href=\\\"{_tx_url('ton:' + h)}\\\">транзакция</a>\\n{DIV}\\n\"\n"
     "                             \"<i>жду зачисления…</i>\")\n"
     "            except Exception:\n"
     "                pass\n"
     "        asyncio.run_coroutine_threadsafe(_go(), _loop)\n\n"
     + o)
g = g.replace(o, n)
o = "TT.sell_pct(c, cfg, pos[\"wallet_id\"], pos[\"mint\"], pct, slip)"
assert g.count(o) == 1, ("call", g.count(o))
g = g.replace(o, o + ", on_sent=_on_sent")
compile(g, p, "exec")
open(p, "w").write(g)
print("OK")
