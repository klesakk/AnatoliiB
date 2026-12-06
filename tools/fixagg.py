P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("    limit = min(int(limit), 100)", "    limit = min(int(limit), 1000)")
one('_FORCE = {"240": ("15", 16)}', '_FORCE = {"240": ("15", 16), "D": ("15", 96)}')
one('        base_f = _fetch(pool, forced[0], 100, net)', '        base_f = _fetch(pool, forced[0], 1000, net)')

one("        if _dage > 45:\n"
    "            threading.Thread(target=_bg_refresh, args=(pool, tf, limit, net),\n"
    "                               daemon=True).start()\n"
    "        return disk",
    "        if _dage > 45:\n"
    "            threading.Thread(target=_bg_refresh, args=(pool, tf, limit, net),\n"
    "                               daemon=True).start()\n"
    "        if len(disk) >= 12:\n"
    "            return disk")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okagg")
