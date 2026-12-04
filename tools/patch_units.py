import pathlib
C = pathlib.Path("services/chart.py")
s = C.read_text(encoding="utf-8")
old = '''    d.text((56, base + 134), "цена %s USD" % _px(price_px), font=_f(17), fill=(118, 130, 146))'''
assert s.count(old) == 1, "label"
s = s.replace(old, '''    d.text((56, base + 134), "цена %s %s" % (_px(price_px), unit),
           font=_f(17), fill=(118, 130, 146))''')
C.write_text(s, encoding="utf-8")

T = pathlib.Path("tg.py")
s = T.read_text(encoding="utf-8")

old = '''            data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
            closes = [float(x["c"]) for x in data if "c" in x]'''
assert s.count(old) == 1, "metrics data"
s = s.replace(old, '''            data = await asyncio.to_thread(CH.candles, pool, tf, 90, "ton") if pool else []
            if len(data) < 20:
                def _smp0():
                    _c0 = _conn()
                    try:
                        return Pos.candles_from_samples(_c0, mint, int(tf))
                    finally:
                        _c0.close()
                _s0 = await asyncio.to_thread(_smp0)
                if len(_s0) > len(data):
                    data = _s0
            if not data and spent and tok:
                _ep0 = spent / tok
                _cp0 = _ep0 * (1 + (pnl or 0) / 100)
                data = [{"o": _ep0, "h": _ep0, "l": _ep0, "c": _ep0},
                        {"o": _cp0, "h": _cp0, "l": _cp0, "c": _cp0}]
            closes = [float(x["c"]) for x in data if "c" in x]''')

old = '''    elif len(m["ohlc"] or []) >= 5:'''
assert s.count(old) == 1, "threshold"
s = s.replace(old, '''    elif len(m["ohlc"] or []) >= 2:''')

old = '''        try:
            path = await asyncio.to_thread(CH.pos_png, m["pnl"], m["spent"], m["tok"], unit_of("ton"),
                                            m["sym"], sig, m["name"], m["img"], m["entry"], m["px"],'''
assert s.count(old) == 1, "pos_png call"
s = s.replace(old, '''        try:
            _u0 = m["usd"] or 0
            path = await asyncio.to_thread(CH.pos_png, m["pnl"], m["spent"], m["tok"], unit_of("ton"),
                                            m["sym"], sig, m["name"], m["img"],
                                            (m["entry"] / _u0) if _u0 else m["entry"],
                                            (m["px"] / _u0) if _u0 else m["px"],''')

old = '''                path = await asyncio.to_thread(CH.pos_chart, data, m["entry"], m["px"], m["sym"], tf,
                                                m["pnl"], m["spent"], m["worth"], w=1000, h=760,
                                                info=info, tokens=m["tok"])'''
assert s.count(old) == 1, "chart call"
s = s.replace(old, '''                _u1 = m["usd"] or 0
                path = await asyncio.to_thread(CH.pos_chart, data,
                                                (m["entry"] / _u1) if _u1 else m["entry"],
                                                (m["px"] / _u1) if _u1 else m["px"], m["sym"], tf,
                                                m["pnl"], m["spent"], m["worth"], w=1000, h=1180,
                                                info=info, tokens=m["tok"])''')

old = '''        pth = await asyncio.to_thread(CH.pos_chart, data, m["entry"], m["px"], m["sym"], tf,
                                      m["pnl"], m["spent"], m["worth"], w=1000, h=760, info=info)'''
assert s.count(old) == 1, "warm call"
s = s.replace(old, '''        _u2 = m["usd"] or 0
        pth = await asyncio.to_thread(CH.pos_chart, data,
                                      (m["entry"] / _u2) if _u2 else m["entry"],
                                      (m["px"] / _u2) if _u2 else m["px"], m["sym"], tf,
                                      m["pnl"], m["spent"], m["worth"], w=1000, h=1180, info=info)''')
T.write_text(s, encoding="utf-8")
print("patched units")
