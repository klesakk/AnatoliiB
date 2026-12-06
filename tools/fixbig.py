P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one('_SUB_TF = {"5": "1", "15": "5", "60": "15", "240": "60", "D": "60"}',
    '_SUB_TF = {"5": "1", "15": "5", "60": "5", "240": "15", "D": "15"}')

one('_SUB_K = {"5": 5, "15": 3, "60": 4, "240": 4, "D": 24}',
    '_SUB_K = {"5": 5, "15": 3, "60": 12, "240": 16, "D": 96}')

one('_FORCE = {"240": ("15", 16), "D": ("15", 96)}',
    '_FORCE = {"60": ("5", 12), "240": ("15", 16), "D": ("15", 96)}')

one('            base = _fetch(pool, sub, min(limit * k, 100), net)',
    '            base = _fetch(pool, sub, min(limit * k, 1000), net)')

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okbig")
