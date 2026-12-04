import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

i = s.index("def chart_caption(m) -> str:")
j = s.index("async def _warm(pid: int")
new = '''def chart_caption(m) -> str:
    _has = bool(m["entry"] and m["px"])
    dist = ((m["px"] - m["entry"]) / m["entry"] * 100) if _has else 0.0
    _d = Pos.ton_delta(m["spent"], m["worth"])
    money = (f"{em('diamond','💎')} <b>{'+' if _d >= 0 else '−'}"
             f"{sol_str(abs(_d))} TON</b>")
    _tag = ("🎯 снайп" if m.get("src") == "снайп"
            else "📡 копия" if m.get("src") else "")
    head = f"<b>{m['sym']}/TON</b> · <b>{m['pnl']:+.2f}%</b>" + (f" · {_tag}" if _tag else "")
    return (head + "\\n" + DIV + "\\n" + money + "\\n"
            "<code>вход      $%s\\nцена      $%s\\nот входа  %s\\n"
            "в позиции %s TON\\nдержим    %s</code>\\n"
            "<i>обновлено %s</i>" % (
                CH._pxf(m["entry"]), CH._pxf(m["px"]),
                ("%+.1f%%" % dist) if _has else "—",
                sol_str(m["worth"]), m.get("dur") or "—",
                time.strftime("%H:%M:%S",
                              time.gmtime(time.time() + (m.get("tz") or 180) * 60))))


'''
s = s[:i] + new + s[j:]

old = '''            data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
            if data:'''
assert s.count(old) == 1, "chart data"
s = s.replace(old, '''            data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
            if len(data) < 20:
                def _smp():
                    _c = _conn()
                    try:
                        return Pos.candles_from_samples(_c, m["mint"], int(tf))
                    finally:
                        _c.close()
                _s = await asyncio.to_thread(_smp)
                if len(_s) > len(data):
                    data = _s
            if data:''')

old = '''        data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
        if not data:
            return'''
assert s.count(old) == 1, "warm data"
s = s.replace(old, '''        data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
        if len(data) < 20:
            def _smp():
                _c = _conn()
                try:
                    return Pos.candles_from_samples(_c, m["mint"], int(tf))
                finally:
                    _c.close()
            _s = await asyncio.to_thread(_smp)
            if len(_s) > len(data):
                data = _s
        if not data:
            return''')

old = '''           "dec": dec, "tok": tok, "spent": spent, "px": px, "usd": usd,'''
assert s.count(old) == 1, "src"
s = s.replace(old, '''           "dec": dec, "tok": tok, "spent": spent, "px": px, "usd": usd,
           "src": (pos.get("source") or ""),''')
P.write_text(s, encoding="utf-8")
print("patched chart")
