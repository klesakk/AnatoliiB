from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")

if "import threading" not in s:
    assert s.count("import io\n") == 1
    s = s.replace("import io\n", "import io\nimport threading\n", 1)

assert s.count("_CACHE = {}") == 1
s = s.replace("_CACHE = {}", '''_GL = threading.Lock()
_GL_AT = 0.0


def _gwait():
    global _GL_AT
    with _GL:
        d = time.time() - _GL_AT
        if d < 1.2:
            time.sleep(1.2 - d)
        _GL_AT = time.time()


_CACHE = {}''', 1)

a = '''    try:
        r = requests.get(BASE.format(net, pool, unit), params={"aggregate": agg, "limit": limit},
                         headers={"Accept": "application/json"}, timeout=10)
        if r.status_code != 200:
            return _ton_candles(pool, tf, limit) if net == "ton" else []'''
b = '''    try:
        r = None
        for _i in range(3):
            _gwait()
            r = requests.get(BASE.format(net, pool, unit), params={"aggregate": agg, "limit": limit},
                             headers={"Accept": "application/json"}, timeout=10)
            if r.status_code == 429:
                time.sleep(0.8 * (_i + 1))
                continue
            break
        if r is None or r.status_code != 200:
            return _ton_candles(pool, tf, limit) if net == "ton" else []'''
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)

a2 = '    if hit and not fresh and _t.time() - hit[0] < 45:'
b2 = '    if hit and not fresh and _t.time() - hit[0] < 120:'
assert s.count(a2) == 1, s.count(a2)
p.write_text(s.replace(a2, b2), encoding="utf-8")
print("written")
