import re
P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:50])
    s = s.replace(a, b)


one('    unit, agg = _MAP.get(tf) or _MAP["15"]\n    url = BASE.format(net, pool, unit)',
    '    unit, agg = _MAP.get(tf) or _MAP["15"]\n    limit = min(int(limit), 100)\n    url = BASE.format(net, pool, unit)')

one('            base = _fetch(pool, sub, min(limit * k, 900), net)',
    '            base = _fetch(pool, sub, min(limit * k, 100), net)')

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("ok240")
