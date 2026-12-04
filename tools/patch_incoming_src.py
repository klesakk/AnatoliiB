import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    _src = ((pos.get("source") if pos else "") or "")
    _lbl = (" · <i>снайп</i>" if _src == "снайп"
            else " · <i>копия</i>" if _src else "")
    cap = (f"{em('drop', '💧')} <b>получено · {sym}</b>{_lbl}\\n{DIV}\\n"
           f"<b>+{tok:,.4f} {sym}</b> · {w_txt}\\n")'''
assert s.count(old) == 1, "incoming head"
s = s.replace(old, '''    _src = ((pos.get("source") if pos else "") or "")
    if _src == "копия":
        _head = f"{em('star', '📡')} <b>копия сделки · {sym}</b>"
        _lead = "сделка кошелька-источника повторена"
        _card, _acc, _glow = "КОПИЯ", (120, 200, 255), (24, 44, 66)
    elif _src == "снайп":
        _head = f"{em('rocket', '🎯')} <b>снайп · {sym}</b>"
        _lead = "свежий минт поймал фильтр"
        _card, _acc, _glow = "СНАЙП", (240, 196, 118), (66, 50, 24)
    else:
        _head = f"{em('drop', '💧')} <b>зачисление · {sym}</b>"
        _lead = "токен пришёл на кошелёк"
        _card, _acc, _glow = "ПОЛУЧЕНО", (240, 196, 118), (66, 50, 24)
    cap = (f"{_head}\\n{DIV}\\n"
           f"<b>+{tok:,.4f} {sym}</b> · {w_txt}\\n"
           f"<i>{_lead}</i>\\n")''')

old2 = '''                                       str(meta.get("holders") or ""), addr, _cl)'''
assert s.count(old2) == 1, "incoming png"
s = s.replace(old2, '''                                       str(meta.get("holders") or ""), addr, _cl,
                                       _card, _acc, _glow)''')

P.write_text(s, encoding="utf-8")
print("patched incoming source")
