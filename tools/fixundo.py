P = "services/chart.py"
s = open(P, encoding="utf-8").read()

A = '''    if _a > 0 or _b > 0:
        _lo_r = min((float(c.get("l") or c["c"]) for c in cs), default=0)
        _hi_r = max((float(c.get("h") or c["c"]) for c in cs), default=0)
        d.rounded_rectangle([56, 864, w - 56, 910], radius=12, fill="#0d141c",
                            outline="#1d2735", width=1)
        _cells = []
        if _a > 0:
            _cells.append(("\\u0412\\u0425\\u041e\\u0414", _px(_a) + " TON", white))
        if _b > 0:
            _cells.append(("\\u0421\\u0415\\u0419\\u0427\\u0410\\u0421", _px(_b) + " TON", acc))
        if _hi_r > 0:
            _cells.append(("MIN / MAX", "%s / %s" % (_px(_lo_r), _px(_hi_r)), (150, 162, 178)))
        for _i, (_l, _v, _c) in enumerate(_cells[:3]):
            _x = 76 + _i * 290
            d.text((_x, 870), _l, font=_f(12), fill=(110, 122, 138))
            d.text((_x, 886), _v, font=_f(19, True), fill=_c)

    inf = info or {}'''

assert s.count(A) == 1, s.count(A)
s = s.replace(A, "    inf = info or {}")

a2 = '_FORCE = {"240": ("60", 4)}'
assert s.count(a2) == 1, s.count(a2)
s = s.replace(a2, '_FORCE = {"240": ("15", 16)}')

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okundo")
