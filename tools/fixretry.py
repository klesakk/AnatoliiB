P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one('_FORCE = {"60": ("5", 12), "240": ("15", 16), "D": ("15", 96)}',
    '_FORCE = {"60": ("5", 12), "240": ("15", 16)}')

one('_SUB_TF = {"5": "1", "15": "5", "60": "5", "240": "15", "D": "15"}',
    '_SUB_TF = {"5": "1", "15": "5", "60": "5", "240": "15", "D": "5"}')

one('_SUB_K = {"5": 5, "15": 3, "60": 12, "240": 16, "D": 96}',
    '_SUB_K = {"5": 5, "15": 3, "60": 12, "240": 16, "D": 288}')

one("           tries: int = 3) -> list:", "           tries: int = 4) -> list:")
one("            if r.status_code == 429:\n                time.sleep(0.6)\n                continue",
    "            if r.status_code == 429:\n                time.sleep(1.2 * (i + 1))\n                continue")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okretry")
