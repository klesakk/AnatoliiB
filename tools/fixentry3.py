P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("                if abs(py - _ey2) < 30:\n"
    "                    py = _ey2 + 30\n"
    "                    if py > y1 - 16:\n"
    "                        py = _ey2 - 30",
    "                if abs(py - _ey2) < 30:\n"
    "                    py = _ey2 - 30 if py <= _ey2 else _ey2 + 30\n"
    "                    py = min(max(py, y0 + 16), y1 - 16)")

one("    if len(data) < 12:\n        return\n    try:\n        os.makedirs(_CH_DIR, exist_ok=True)",
    "    if len(data) < 6:\n        return\n    try:\n        os.makedirs(_CH_DIR, exist_ok=True)")

one("        _ttl = 120 if len(hit[1]) >= 20 else 20",
    "        _ttl = 120 if len(hit[1]) >= 20 else 45")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okentry3")
