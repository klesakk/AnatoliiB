"""Percentile y-range and clamped price badge on the token card.

Run: ./.venv/bin/python tools/yscale.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

a = '''    n = len(data)
    hi, lo = _band(data)
    span = (hi - lo) or 1.0
'''
assert s.count(a) == 1, "band: %d" % s.count(a)
s = s.replace(a, '''    n = len(data)
    _vv = sorted(float(c["c"]) for c in data if float(c.get("c") or 0) > 0) or [1.0]
    _nn = len(_vv)
    lo = _vv[int(_nn * 0.10)]
    hi = _vv[max(int(_nn * 0.90) - 1, 0)]
    if hi <= lo:
        hi, lo = _vv[-1], _vv[0]
    if hi <= lo:
        hi = (hi or 1.0) * 1.01
        lo = (lo or 1.0) * 0.99
    span = (hi - lo) or 1.0
''')

b = "    ly = y(last[\"c\"])\n"
assert s.count(b) == 1, "badge: %d" % s.count(b)
s = s.replace(b, "    ly = min(max(y(last[\"c\"]), top + 14), bot - 14)\n")

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
