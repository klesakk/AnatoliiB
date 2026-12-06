P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("_RC: dict = {}", "_RC: dict = {}\n_R2M: dict = {}")

one("    if out:\n        _RC[key] = (time.time(), out)\n    return out",
    "    if out:\n        _RC[key] = (time.time(), out)\n        _R2M[(net, out)] = mint\n    return out")

SMP = '''
def _samples(pool: str, tf: str, limit: int) -> list:
    mint = _R2M.get(("ton", pool)) or ""
    if not mint:
        return []
    step_min = max(1, int(_SECS.get(tf, 900) / 60))
    try:
        import db as _db
        import services.positions as _pos
        _c = _db.connect(_db_path())
        try:
            out = _pos.candles_from_samples(_c, mint, step_min, limit)
        finally:
            _c.close()
    except Exception:
        return []
    return out[-limit:]


_MAP = {"1"'''

one('_MAP = {"1"', SMP)

one("    if not data:\n        data = _fetch(pool, tf, limit, net)\n    if len(data) < _MIN_OK:",
    "    if not data:\n        data = _fetch(pool, tf, limit, net)\n"
    "    if len(data) < 24 and net == \"ton\":\n"
    "        _sm = _samples(pool, tf, limit)\n"
    "        if len(_sm) > len(data):\n"
    "            data = _sm\n"
    "    if len(data) < _MIN_OK:")

one('        if p:\n            out.append(p)', '        if p:\n            out.append(p)\n            _R2M[("ton", p)] = r["mint"]')

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("oksamples")
