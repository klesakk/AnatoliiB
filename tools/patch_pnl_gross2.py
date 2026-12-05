import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''           "entry": Pos.usd_entry(pos, usd) or ((spent * usd / tok) if tok else 0.0), "worth": worth, "pnl": pnl,'''
assert s.count(old) == 1, "out dict"
s = s.replace(old, '''           "entry": Pos.usd_entry(pos, usd) or ((spent * usd / tok) if tok else 0.0), "worth": worth, "gross": gross, "pnl": pnl,''')

old = '''    pnl = ((worth - spent) / spent * 100) if spent else 0.0'''
assert s.count(old) == 1, "pnl"
s = s.replace(old, '''    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0''')

old = '''    _d = Pos.ton_delta(m["spent"], m["worth"])'''
assert s.count(old) == 2, "delta"
s = s.replace(old, '''    _d = Pos.ton_delta(m["spent"], m.get("gross") or m["worth"])''')

old = '''    pid = pid or STATE_DATA.get(uid, {}).get("pos_id") or await asyncio.to_thread(last_open_pid, uid)
    if not pid:
        await screen_main(bot, chat_id, uid, "начни заново")
        return
'''
assert s.count(old) == 1, "do_sell head"
s = s.replace(old, '''    pid = pid or STATE_DATA.get(uid, {}).get("pos_id") or await asyncio.to_thread(last_open_pid, uid)
    if not pid:
        await screen_main(bot, chat_id, uid, "начни заново")
        return
    try:
        await render(bot, chat_id, uid,
                     f"{em('sell', '🔴')} <b>продаю {pct}%</b>\\n{DIV}\\n"
                     "<i>собираю маршрут, подписываю, отправляю…</i>\\n"
                     "<i>экран обновится сам, жми кнопки после</i>")
    except Exception:
        pass
''')

P.write_text(s, encoding="utf-8")
print("patched gross2")
