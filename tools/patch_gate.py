from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")

a0 = "import io\n"
assert s.count(a0) == 1
if "import threading" not in s:
    s = s.replace(a0, "import io\nimport threading\n", 1)

a1 = "_CACHE = {}"
b1 = '''_GL = threading.Lock()
_GL_AT = 0.0


def _gwait():
    global _GL_AT
    with _GL:
        d = time.time() - _GL_AT
        if d < 1.1:
            time.sleep(1.1 - d)
        _GL_AT = time.time()


_CACHE = {}'''
assert s.count(a1) == 1
s = s.replace(a1, b1, 1)

a2 = '''        for _i in range(3):
            r = requests.get(BASE.format(net, pool, unit), params={"aggregate": agg, "limit": limit},
                             headers={"Accept": "application/json"}, timeout=10)
            if r.status_code == 429:
                time.sleep(0.5 * (_i + 1))
                continue'''
b2 = '''        for _i in range(4):
            _gwait()
            r = requests.get(BASE.format(net, pool, unit), params={"aggregate": agg, "limit": limit},
                             headers={"Accept": "application/json"}, timeout=10)
            if r.status_code == 429:
                time.sleep(1.0 * (_i + 1))
                continue'''
assert s.count(a2) == 1, s.count(a2)
p.write_text(s.replace(a2, b2), encoding="utf-8")
print("written")
