P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)


def swap(name, stop, new):
    global s
    i = s.index("def %s(" % name)
    j = s.index(stop, i)
    s = s[:i] + new.strip("\n") + "\n\n" + s[j:].lstrip("\n")


BAND = '''
def _band(data: list) -> tuple:
    vals = sorted(float(c["c"]) for c in data if float(c.get("c") or 0) > 0)
    if not vals:
        vals = sorted(float(c["c"]) for c in data)
    n = len(vals)
    k = max(1, int(n * 0.12)) if n >= 4 else 0
    if n - 2 * k >= 2:
        vals = vals[k:n - k]
    lo = vals[0]
    hi = vals[-1]
    base = (hi - lo) or (abs(hi) or 1.0) * 0.01
    last = float(data[-1]["c"])
    if last > 0 and (last > hi or last < lo):
        nh = max(hi, last)
        nl = min(lo, last)
        if (nh - nl) <= base * 2.2:
            hi, lo = nh, nl
    if hi <= lo:
        mid = (hi + lo) / 2.0
        pad = abs(mid) * 0.02 or abs(hi) * 0.02 or 1e-12
        hi, lo = mid + pad, mid - pad
    else:
        pad = (hi - lo) * 0.10
        hi += pad
        lo -= pad
    return hi, lo
'''

swap("_band", "\n\n_G_LOCK", BAND)
one("_GAP = 2.5", "_GAP = 1.0")
one('def _ton_candles(pool: str, tf: str = "15", limit: int = 80) -> list:',
    'def _ton_candles(pool: str, tf: str = "15", limit: int = 80, pages: int = 2) -> list:')
one("    for _pg in range(5):", "    for _pg in range(max(1, pages)):")
one("            if r.status_code == 429:\n                time.sleep(2.0 * (i + 1))\n                continue",
    "            if r.status_code == 429:\n                break")
one('        base = _ton_candles(pool, "1", 500)', '        base = _ton_candles(pool, "1", 500, pages=3)')
one("            if _v > hi and _v - hi <= _sp * 0.40:\n                hi = _v + _sp * 0.04\n"
    "            elif _v < lo and lo - _v <= _sp * 0.40:\n                lo = _v - _sp * 0.04",
    "            if _v > hi and _v - hi <= _sp * 0.25:\n                hi = _v + _sp * 0.02\n"
    "            elif _v < lo and lo - _v <= _sp * 0.25:\n                lo = _v - _sp * 0.02")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okband")
