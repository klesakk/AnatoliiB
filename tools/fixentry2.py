P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("        if _b > 0:\n            py = _y(_b)\n            l2 = _px(_b)",
    "        if _b > 0:\n            py = _y(_b)\n"
    "            if _a > 0 and lo <= _a <= hi:\n"
    "                _ey2 = _y(_a)\n"
    "                if abs(py - _ey2) < 30:\n"
    "                    py = _ey2 + 30\n"
    "                    if py > y1 - 16:\n"
    "                        py = _ey2 - 30\n"
    "            l2 = _px(_b)")

one("                    for g in range(1, int(gap)):",
    "                    for g in range(1, min(int(gap), 7)):")

one("        time.sleep(12)", "        time.sleep(6)")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okentry2")
