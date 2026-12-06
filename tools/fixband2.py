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
    med = vals[len(vals) // 2]
    keep = [v for v in vals if med * 0.82 <= v <= med * 1.18] or vals
    lo = keep[0]
    hi = keep[-1]
    base = (hi - lo) or (abs(hi) or 1.0) * 0.01
    last = float(data[-1]["c"])
    if last > 0 and (last > hi or last < lo):
        nh = max(hi, last)
        nl = min(lo, last)
        if (nh - nl) <= base * 2.6:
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

one('_SUB_TF = {"5": "1", "15": "5", "60": "15", "240": "60", "D": "240"}\n'
    '_SUB_K = {"5": 5, "15": 3, "60": 4, "240": 4, "D": 6}',
    '_SUB_TF = {"5": "1", "15": "5", "60": "15", "240": "60", "D": "60"}\n'
    '_SUB_K = {"5": 5, "15": 3, "60": 4, "240": 4, "D": 24}\n'
    '_FORCE = {"240": ("60", 4)}')

one("    data = _fetch(pool, tf, limit, net)\n    if len(data) < _MIN_OK:",
    "    data = []\n"
    "    forced = _FORCE.get(tf)\n"
    "    if forced:\n"
    "        base_f = _fetch(pool, forced[0], 100, net)\n"
    "        if base_f:\n"
    "            data = _agg(base_f, forced[1])[-limit:]\n"
    "    if not data:\n"
    "        data = _fetch(pool, tf, limit, net)\n"
    "    if len(data) < _MIN_OK:")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okband2")
