P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one('                        out.append({"t": pt + g * step, "o": pc, "h": pc, "l": pc, "c": pc})',
    '                        out.append({"t": pt + g * step, "f": 1, "o": pc, "h": pc, "l": pc, "c": pc})')

one("        bw = max(3, min(9, int(step * 0.5)))", "        bw = max(4, min(12, int(step * 0.72)))")

one("            o_ = float(c.get(\"o\") or c[\"c\"])\n"
    "            cl = float(c[\"c\"])\n"
    "            h_ = float(c.get(\"h\") or cl)\n"
    "            l_ = float(c.get(\"l\") or cl)\n"
    "            col = (46, 204, 113) if cl >= o_ else (231, 76, 60)\n"
    "            d.line([cx, _y(h_), cx, _y(l_)], fill=col, width=2)\n"
    "            top, bot = _y(max(o_, cl)), _y(min(o_, cl))\n"
    "            if bot - top < 2:\n                bot = top + 2",
    "            cl = float(c[\"c\"])\n"
    "            if c.get(\"f\"):\n"
    "                _yy = _y(cl)\n"
    "                d.rectangle([cx - 1, _yy - 1, cx + 1, _yy + 1], fill=(62, 74, 90))\n"
    "                continue\n"
    "            o_ = float(c.get(\"o\") or cl)\n"
    "            h_ = float(c.get(\"h\") or cl)\n"
    "            l_ = float(c.get(\"l\") or cl)\n"
    "            col = (52, 226, 130) if cl >= o_ else (240, 88, 72)\n"
    "            d.line([cx, _y(h_), cx, _y(l_)], fill=col, width=2)\n"
    "            top, bot = _y(max(o_, cl)), _y(min(o_, cl))\n"
    "            if bot - top < 3:\n                bot = top + 3")

one("        bw = max(1.6, min(step * 0.55, 18))", "        bw = max(2.4, min(step * 0.7, 18))")

one("            col = green if c[\"c\"] >= c[\"o\"] else red\n"
    "            d.line([(cx, y(c[\"h\"])), (cx, y(c[\"l\"]))], fill=col, width=1)\n"
    "            t, b = y(max(c[\"o\"], c[\"c\"])), y(min(c[\"o\"], c[\"c\"]))\n"
    "            d.rectangle([cx - bw / 2, t, cx + bw / 2, max(b, t + 2)], fill=col)",
    "            if c.get(\"f\"):\n"
    "                _yy = y(c[\"c\"])\n"
    "                d.rectangle([cx - 1, _yy - 1, cx + 1, _yy + 1], fill=(62, 74, 90))\n"
    "                continue\n"
    "            col = green if c[\"c\"] >= c[\"o\"] else red\n"
    "            d.line([(cx, y(c[\"h\"])), (cx, y(c[\"l\"]))], fill=col, width=1)\n"
    "            t, b = y(max(c[\"o\"], c[\"c\"])), y(min(c[\"o\"], c[\"c\"]))\n"
    "            d.rectangle([cx - bw / 2, t, cx + bw / 2, max(b, t + 3)], fill=col)")

one("        for k in range(5):\n            gy = y0 + (y1 - y0) * k / 4",
    "        for k in range(4):\n            gy = y0 + (y1 - y0) * k / 3", 2)
one("d.text((x1 + 26, gy - 8), _px(hi - (hi - lo) * k / 4)",
    "d.text((x1 + 26, gy - 8), _px(hi - (hi - lo) * k / 3)", 2)

one("    for i2 in range(5):\n        lv = lo + span * i2 / 4",
    "    for i2 in range(4):\n        lv = lo + span * i2 / 3")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okclean")
