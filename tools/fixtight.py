P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("        if _n >= 24:\n            step = (x1 - x0) / max(1, _n - 1)\n"
    "        else:\n            step = min(34.0, (x1 - x0) / max(1, _n - 1))",
    "        if _n >= 40:\n            step = (x1 - x0) / max(1, _n - 1)\n"
    "        else:\n            step = min(26.0, (x1 - x0) / max(1, _n - 1))")

one("        bw = max(4, min(12, int(step * 0.72)))", "        bw = max(5, min(17, int(step * 0.8)))")

one("        if n >= 24:\n            step = (right - left) / n\n            off = step / 2\n"
    "        else:\n            step = min(38.0, (right - left) / max(1, n))\n            off = 0.0",
    "        if n >= 40:\n            step = (right - left) / n\n            off = step / 2\n"
    "        else:\n            step = min(28.0, (right - left) / max(1, n))\n            off = 0.0")

one("        bw = max(2.4, min(step * 0.7, 18))", "        bw = max(2.6, min(step * 0.8, 17))")

one("if n >= 24 else (right - (n - 1 - i2) * step - step / 2)", "if n >= 40 else (right - (n - 1 - i2) * step - step / 2)", 2)

one("        if n >= 24:\n            d.line(pts, fill=accent_d, width=4, joint=\"curve\")",
    "        if n >= 40:\n            d.line(pts, fill=accent_d, width=4, joint=\"curve\")")

one("                    for g in range(1, min(int(gap), 7)):",
    "                    for g in range(1, min(int(gap), 10)):")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("oktight")
