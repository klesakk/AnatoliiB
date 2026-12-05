from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub('_MAP = {"5": ("minute", 5), "15": ("minute", 15), "60": ("hour", 1), "240": ("hour", 4)}',
    '_MAP = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15), "60": ("hour", 1), "240": ("hour", 4), "D": ("day", 1)}', "map")

if "import threading" not in s:
    sub("import io\n", "import io\nimport threading\n", "imp")
sub("_CACHE = {}", '''_GL = threading.Lock()
_GL_AT = 0.0


def _gwait():
    global _GL_AT
    with _GL:
        d = time.time() - _GL_AT
        if d < 2.5:
            time.sleep(2.5 - d)
        _GL_AT = time.time()


_CACHE = {}''', "gate")

sub('''    try:
        r = requests.get(BASE.format(net, pool, unit), params={"aggregate": agg, "limit": limit},
                         headers={"Accept": "application/json"}, timeout=10)
        if r.status_code != 200:
            return _ton_candles(pool, tf, limit) if net == "ton" else []''',
'''    try:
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
            return _ton_candles(pool, tf, limit) if net == "ton" else []''', "retry")

sub('    if hit and not fresh and _t.time() - hit[0] < 45:',
    '    if hit and not fresh and _t.time() - hit[0] < 120:', "ttl")

sub('''    if data and len(data) < 12 and tf in ("240", "D"):
        _sub = "60" if tf == "240" else "240"
        _k = 4 if tf == "240" else 6
        try:
            _b = _fetch(pool, _sub, limit * _k, net)
            if _b:
                data = _agg(_b, _k)[-limit:]
        except Exception:
            pass''',
'''    if len(data) < 40 and tf in ("60", "240", "D"):
        _sub, _k = {"60": ("15", 4), "240": ("15", 16), "D": ("240", 6)}[tf]
        try:
            _b = _fetch(pool, _sub, min(limit * _k, 1000), net)
            if len(_b) > len(data):
                data = _agg(_b, _k)[-limit:]
        except Exception:
            pass
    if len(data) > 6:
        try:
            _s = sorted(c["c"] for c in data)
            _med = _s[len(_s) // 2]
            if _med > 0:
                data = [c for c in data if c["h"] <= _med * 6 and c["l"] >= _med / 6]
        except Exception:
            pass''', "agg+out")

sub("    _few = _sparse or _flat", "    _few = _flat or len(cs) < 2", "few")

sub('''        else:
            bw = max(3, min(13, int(step * 0.7)))''',
'''        else:
            if _sparse:
                d.text((x0 + 12, y0 + 12), "мало данных · свечи собираются",
                       font=_f(16), fill=soft)
            bw = max(3, min(13, int(step * 0.7)))''', "note")

sub('''        lo = min(min(vals), _a or min(vals))
        hi = max(max(vals), _b or max(vals))''',
'''        lo = min(vals)
        hi = max(vals)''', "range")
p.write_text(s, encoding="utf-8")
print("written")
