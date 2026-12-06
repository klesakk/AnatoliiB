P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("    x0, x1, y0, y1 = 44, 900, 152, 860\n    if len(cs) >= 2:",
    "    if cs and _b > 0:\n"
    "        _lc = float(cs[-1][\"c\"] or 0)\n"
    "        if _lc > 0 and abs(_lc - _b) / _b > 0.15:\n"
    "            _kk = _b / _lc\n"
    "            cs = [dict(c, o=float(c.get(\"o\") or c[\"c\"]) * _kk,\n"
    "                       h=float(c.get(\"h\") or c[\"c\"]) * _kk,\n"
    "                       l=float(c.get(\"l\") or c[\"c\"]) * _kk,\n"
    "                       c=float(c[\"c\"]) * _kk) for c in cs]\n"
    "    x0, x1, y0, y1 = 44, 900, 152, 860\n    if len(cs) >= 2:")

one("                d.rectangle([cx - 1, _yy - 1, cx + 1, _yy + 1], fill=(62, 74, 90))",
    "                d.rectangle([cx - bw / 2, _yy - 1, cx + bw / 2, _yy + 1], fill=(58, 70, 86))",
    2)

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okscale")
