import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

# 1. шкала правее, пилюля не заезжает на неё
old = '''            d.text((x1 + 12, gy - 8), _px(hi - (hi - lo) * k / 4), font=_f(15), fill=(96, 108, 124))'''
assert s.count(old) == 1, "axis"
s = s.replace(old, '''            d.text((x1 + 26, gy - 8), _px(hi - (hi - lo) * k / 4), font=_f(15), fill=(96, 108, 124))''')
old = '''            d.rounded_rectangle([x1 - t2 - 16, py - 14, x1 + 10, py + 14], radius=6, fill=acc)
            d.text((x1 - t2 - 4, py - 11), l2, font=_f(17, True), fill=(8, 11, 16))'''
assert s.count(old) == 1, "pill"
s = s.replace(old, '''            d.rounded_rectangle([x1 - t2 - 22, py - 14, x1 - 6, py + 14], radius=6, fill=acc)
            d.text((x1 - t2 - 16, py - 11), l2, font=_f(17, True), fill=(8, 11, 16))''')

# 2. подпись входа слева
old = '''                d.text((x1 - 4, ey - 19), "вход $", font=_f(15, True), fill=white, anchor="ra")'''
assert s.count(old) == 1, "entry"
s = s.replace(old, '''                d.text((x0 + 6, ey - 19), "вход $", font=_f(15, True), fill=white, anchor="la")''')

# 3. при двух точках — ровная линия по текущей цене, без фальшивой диагонали
old = '''    if 1 < len(cs) < 8:
        _a, _b = float(cs[0]["c"]), float(cs[-1]["c"])'''
assert s.count(old) == 1, "interp"
s = s.replace(old, '''    if 1 < len(cs) < 8 and _sparse and cur > 0:
        cs = [dict(o=cur, h=cur, l=cur, c=cur) for _k in range(24)]
    elif 1 < len(cs) < 8:
        _a, _b = float(cs[0]["c"]), float(cs[-1]["c"])''')

# 4. заливка ярче
old = '''                _k = 0.05 + 0.26 * (1.0 - _t)'''
assert s.count(old) == 1, "grad"
s = s.replace(old, '''                _k = 0.10 + 0.45 * (1.0 - _t)''')
P.write_text(s, encoding="utf-8")
print("ok")
