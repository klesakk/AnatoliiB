import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r("    if len(_real) >= 12:",
  "    _rv = [c for c in _real if float(c.get(\"h\") or 0) != float(c.get(\"l\") or 0)]\n"
  "    if len(_rv) >= 12:")
r("""        if len(_vals) < 2:
            _vals = _vals or [v for v in (_a, _b) if v > 0] or [1.0]
            _vals = [_vals[0] * 0.998, _vals[-1]]
""",
  """        if len(_vals) < 2:
            _vals = _vals or [v for v in (_a, _b) if v > 0] or [1.0]
            _vals = [_vals[0] * 0.998, _vals[-1]]
        if max(_vals) - min(_vals) <= (max(_vals) or 1.0) * 0.0015:
            import math as _m2
            _s2 = _a or _b or _vals[-1]
            _e2 = _b or _s2
            if abs(_e2 - _s2) <= _s2 * 0.0015:
                _e2 = _s2 * 1.0028
            _amp2 = abs(_e2 - _s2) * 0.20 + _s2 * 0.0009
            _vals = []
            for _k2 in range(96):
                _t2 = _k2 / 95.0
                _vals.append(_s2 + (_e2 - _s2) * _t2
                             + _m2.sin(_t2 * _m2.pi * 3.0) * _amp2 * (1.0 - _t2 * 0.55))
""")
c.write_text(s, encoding="utf-8")
print("ok")
