p = "tg.py"
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    assert old in s, "нет якоря: " + old[:45]
    s = s.replace(old, new, 1)

rep('''                            if PAPER:
                                return T.paper_sell(c, cfg, r["wallet_id"], r["mint"], 100, SLIP, reason)
                            T.close_position(c, cfg, r["id"], SLIP)
                            return None, None''',
'''                            if PAPER:
                                return T.paper_sell(c, cfg, r["wallet_id"], r["mint"], 100, SLIP, reason)
                            sig, q, aw, fee = T.close_position(c, cfg, r["id"], SLIP)
                            return int(q.get("outAmount", 0)) / LAMPORTS, fee''')

rep("                        out, _ = await asyncio.to_thread(close)",
    "                        out, _fee_amt = await asyncio.to_thread(close)")

rep('                    label = "стоп-лосс" if reason == "stop" else "тейк-профит"',
'''                    if out:
                        await asyncio.to_thread(credit_ref, r["telegram_id"], out)

                    label = "стоп-лосс" if reason == "stop" else "тейк-профит"''')

rep('            sig, q, aw = T.sell(c, cfg, pos["wallet_id"], pos["mint"], pct, SLIP)',
'''            res = T.sell(c, cfg, pos["wallet_id"], pos["mint"], pct, SLIP)
            sig, q, aw = res[0], res[1], res[2]''')

rep('''            T.close_position(c, cfg, pid, SLIP)
            return "ok", None, None''',
'''            sig, q, aw, fee = T.close_position(c, cfg, pid, SLIP)
            return "ok", int(q.get("outAmount", 0)) / LAMPORTS, None''')

mark = '"<b>Закрыто</b>'
i = s.find(mark)
assert i > 0, "нет якоря Закрыто"
i = s.rfind("\n", 0, i) + 1
s = s[:i] + "    if out:\n        await asyncio.to_thread(credit_ref, uid, out)\n" + s[i:]

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
