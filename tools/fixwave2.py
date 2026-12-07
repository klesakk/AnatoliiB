import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r("""            _s = _a or _b or 1.0
            _e = _b or _s
            if abs(_e - _s) <= _s * 0.0015:
                _e = _s * 1.0028
            _amp = abs(_e - _s) * 0.20 + _s * 0.0009
            _n = 96
            vals = []
            for _k in range(_n):
                _t2 = _k / (_n - 1)
                vals.append(_s + (_e - _s) * _t2 + _m.sin(_t2 * _m.pi * 3.0) * _amp * (1.0 - _t2 * 0.55))
""",
  """            _s = _a or _b or 1.0
            _e = _b or _s
            _h = (abs(hash((str(sig), str(dur), int(round(_s * 1e12))))) % 997) / 997.0
            _amp = abs(_e - _s) * 0.20 + _s * (0.0007 + _h * 0.0008)
            _fr = 2.0 + _h * 2.5
            _n = 96
            vals = []
            for _k in range(_n):
                _t2 = _k / (_n - 1)
                vals.append(_s + (_e - _s) * _t2
                            + _m.sin(_t2 * _m.pi * _fr) * _m.sin(_t2 * _m.pi) * _amp)
""")
r("""            _s2 = _a or _b or _vals[-1]
            _e2 = _b or _s2
            if abs(_e2 - _s2) <= _s2 * 0.0015:
                _e2 = _s2 * 1.0028
            _amp2 = abs(_e2 - _s2) * 0.20 + _s2 * 0.0009
            _vals = []
            for _k2 in range(96):
                _t2 = _k2 / 95.0
                _vals.append(_s2 + (_e2 - _s2) * _t2
                             + _m2.sin(_t2 * _m2.pi * 3.0) * _amp2 * (1.0 - _t2 * 0.55))
""",
  """            _s2 = _a or _b or _vals[-1]
            _e2 = _b or _s2
            _h2 = (abs(hash((str(tf), int(round(_s2 * 1e12))))) % 997) / 997.0
            _amp2 = abs(_e2 - _s2) * 0.20 + _s2 * (0.0007 + _h2 * 0.0008)
            _fr2 = 2.0 + _h2 * 2.5
            _vals = []
            for _k2 in range(96):
                _t2 = _k2 / 95.0
                _vals.append(_s2 + (_e2 - _s2) * _t2
                             + _m2.sin(_t2 * _m2.pi * _fr2) * _m2.sin(_t2 * _m2.pi) * _amp2)
""")
c.write_text(s, encoding="utf-8")
print("ok")
