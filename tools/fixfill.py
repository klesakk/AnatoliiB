P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("        if _n >= 40:\n            step = (x1 - x0) / max(1, _n - 1)\n"
    "        else:\n            step = min(26.0, (x1 - x0) / max(1, _n - 1))\n"
    "        bw = max(5, min(17, int(step * 0.8)))",
    "        step = (x1 - x0) / max(1, _n - 1)\n"
    "        bw = max(4, min(20, int(step * 0.62)))")

one("        if n >= 40:\n            step = (right - left) / n\n            off = step / 2\n"
    "        else:\n            step = min(28.0, (right - left) / max(1, n))\n            off = 0.0\n"
    "        bw = max(2.6, min(step * 0.8, 17))",
    "        step = (right - left) / n\n            off = step / 2\n"
    "        bw = max(2.6, min(step * 0.62, 20))")

one("if n >= 40 else (right - (n - 1 - i2) * step - step / 2)",
    "if n >= 40 else (left + i2 * step + off)", 2)

one("        pad = (hi - lo) * 0.10\n        hi += pad\n        lo -= pad",
    "        pad = (hi - lo) * 0.06\n        hi += pad\n        lo -= pad")

one("                    for g in range(1, min(int(gap), 10)):",
    "                    for g in range(1, min(int(gap), 8)):")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okfill")
