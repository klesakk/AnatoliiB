import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    if 1 < len(cs) < 8 and _sparse and cur > 0:
        cs = [dict(o=cur, h=cur, l=cur, c=cur) for _k in range(24)]
    elif 1 < len(cs) < 8:
        _a, _b = float(cs[0]["c"]), float(cs[-1]["c"])
        _n = 24'''
assert s.count(old) == 1, "sparse"
s = s.replace(old, '''    if 1 < len(cs) < 8:
        _a, _b = float(cs[0]["c"]), float(cs[-1]["c"])
        if _a == _b:
            _a = entry or _a
            _b = cur or _b
        _n = 24''')

old = '''        if hi <= lo:
            hi = lo * 1.02 or 1.0'''
assert s.count(old) == 1, "band"
s = s.replace(old, '''        if hi <= lo:
            _p = (abs(hi) or 1.0) * 0.012
            lo -= _p
            hi += _p''')

old = '''                d.text((x0 + 6, ey - 19), "вход $", font=_f(15, True), fill=white, anchor="la")'''
assert s.count(old) == 1, "entry inside"
s = s.replace(old, '''                d.text((x0 + 6, ey - 19), "вход", font=_f(15, True), fill=white, anchor="la")''')

old = '''                el = ("вход $%.8f ↑" if entry > hi else "вход $%.8f ↓") % entry
                d.rounded_rectangle([x0, y0 - 26, x0 + 182, y0 - 3], radius=6, fill="#101821")
                d.text((x0 + 9, y0 - 23), el, font=_f(14, True), fill=white)'''
assert s.count(old) == 1, "entry out"
s = s.replace(old, '''                el = ("вход %.8f ↑" if entry > hi else "вход %.8f ↓") % entry
                _ew = d.textlength(el, font=_f(14, True)) + 18
                d.rounded_rectangle([x0, y0 - 26, x0 + _ew, y0 - 3], radius=6, fill="#101821")
                d.text((x0 + 9, y0 - 23), el, font=_f(14, True), fill=white)''')

P.write_text(s, encoding="utf-8")
print("patched chart sparse")
