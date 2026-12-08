"""Log price scale on the token card when the range is wide.

Run: ./.venv/bin/python tools/logscale.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

a = '''    def y(v):
        t = (float(v) - lo) / span
        return bot - max(0.0, min(1.0, t)) * (bot - top)

    for i2 in range(4):
        lv = lo + span * i2 / 3
        yy = y(lv)
'''
assert s.count(a) == 1, "y: %d" % s.count(a)
s = s.replace(a, '''    import math as _m3
    _lg = (hi / (lo or 1e-12)) > 2.0
    _lh = _m3.log10(hi) if _lg else 0.0
    _ll = _m3.log10(lo) if _lg else 0.0

    def y(v):
        v = float(v)
        if _lg:
            t = (_m3.log10(v) - _ll) / ((_lh - _ll) or 1.0)
        else:
            t = (v - lo) / span
        return bot - max(0.0, min(1.0, t)) * (bot - top)

    for i2 in range(4):
        lv = (10 ** (_ll + (_lh - _ll) * i2 / 3)) if _lg else (lo + span * i2 / 3)
        yy = y(lv)
''')

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
