import pathlib
T = pathlib.Path("tg.py")
s = T.read_text(encoding="utf-8")

old = '''    meta, usd, ex = await asyncio.gather(_meta(), _usd(), _ex())
    px = float(ex.get("price") or 0)'''
assert s.count(old) == 1, "px"
s = s.replace(old, '''    meta, usd, ex = await asyncio.gather(_meta(), _usd(), _ex())
    px = float(ex.get("price") or 0)
    try:
        _pt0 = float(await asyncio.to_thread(Pos.current_price_ton, pos))
    except Exception:
        _pt0 = 0.0''')

old = '''           "entry": Pos.usd_entry(pos, usd) or ((spent * usd / tok) if tok else 0.0), "worth": worth, "pnl": pnl,'''
assert s.count(old) == 1, "entry"
s = s.replace(old, '''           "entry": Pos.usd_entry(pos, usd) or ((spent * usd / tok) if tok else 0.0), "worth": worth, "pnl": pnl,
           "entry_ton": (spent / tok) if tok else 0.0,
           "px_ton": _pt0 or ((px / usd) if (usd and px) else 0.0),''')

old = '''            _u0 = m["usd"] or 0
            path = await asyncio.to_thread(CH.pos_png, m["pnl"], m["spent"], m["tok"], unit_of("ton"),
                                            m["sym"], sig, m["name"], m["img"],
                                            (m["entry"] / _u0) if _u0 else m["entry"],
                                            (m["px"] / _u0) if _u0 else m["px"],'''
assert s.count(old) == 1, "pos_png"
s = s.replace(old, '''            path = await asyncio.to_thread(CH.pos_png, m["pnl"], m["spent"], m["tok"], unit_of("ton"),
                                            m["sym"], sig, m["name"], m["img"],
                                            m["entry_ton"], m["px_ton"],''')

old = '''                _u1 = m["usd"] or 0
                path = await asyncio.to_thread(CH.pos_chart, data,
                                                (m["entry"] / _u1) if _u1 else m["entry"],
                                                (m["px"] / _u1) if _u1 else m["px"], m["sym"], tf,'''
assert s.count(old) == 1, "chart"
s = s.replace(old, '''                path = await asyncio.to_thread(CH.pos_chart, data,
                                                m["entry_ton"], m["px_ton"], m["sym"], tf,''')

old = '''        _u2 = m["usd"] or 0
        pth = await asyncio.to_thread(CH.pos_chart, data,
                                      (m["entry"] / _u2) if _u2 else m["entry"],
                                      (m["px"] / _u2) if _u2 else m["px"], m["sym"], tf,'''
assert s.count(old) == 1, "warm"
s = s.replace(old, '''        pth = await asyncio.to_thread(CH.pos_chart, data,
                                      m["entry_ton"], m["px_ton"], m["sym"], tf,''')
T.write_text(s, encoding="utf-8")

C = pathlib.Path("services/chart.py")
s = C.read_text(encoding="utf-8")
old = '''                    od.text((x1 - 6, ey - 19), "вход", font=_f(15, True), fill=(240, 244, 250), anchor="ra")'''
assert s.count(old) == 1, "entry label"
s = s.replace(old, '''                    od.text((x0 + 10, ey - 19), "вход", font=_f(15, True), fill=(240, 244, 250))''')
C.write_text(s, encoding="utf-8")
print("units2 ok")
