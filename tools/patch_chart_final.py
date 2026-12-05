import io
p = 'services/chart.py'
s = io.open(p, encoding='utf-8').read()
i1 = s.index('    cs = [x for x in list(data or [])')
i2 = s.index('        hi += pad\n', i1) + len('        hi += pad\n')
new = '''    cs = [x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")]
    _a = float(entry or 0)
    _b = float(cur or 0)
    if not _a and cs:
        _a = float(cs[0]["c"] or 0)
    if not _b and cs:
        _b = float(cs[-1]["c"] or 0)
    _raw = [float(c["c"]) for c in cs if float(c.get("c") or 0) > 0]
    _flat = (not _raw) or (max(_raw) - min(_raw)) <= max(_raw) * 0.0015
    _sparse = len(cs) < 8
    _few = _sparse or _flat
    if _few:
        import math as _m
        _s = _a or _b or 1.0
        _e = _b or _s
        if abs(_e - _s) <= _s * 0.0015:
            _e = _s * 1.005
        _amp = abs(_e - _s) * 0.32 + _s * 0.0020
        _n = 60
        cs = []
        for _k in range(_n):
            _t2 = _k / (_n - 1)
            _v = _s + (_e - _s) * _t2 + _m.sin(_t2 * _m.pi * 5.0) * _amp * (1.0 - _t2)
            cs.append(dict(o=_v, h=_v * 1.0015, l=_v * 0.9985, c=_v))
    vals = [float(c["c"]) for c in cs]
    if len(vals) >= 2:
        lo = min(min(vals), _a or min(vals))
        hi = max(max(vals), _b or max(vals))
        if hi - lo <= (hi or 1.0) * 0.004:
            _mid = ((hi + lo) / 2.0) or (hi or 1.0)
            _p = _mid * 0.02
            lo -= _p
            hi += _p
        pad = (hi - lo) * 0.10
        lo -= pad
        hi += pad
'''
s = s[:i1] + new + s[i2:]
io.open(p, 'w', encoding='utf-8').write(s)
print('CHART_OK')
