p = "/opt/pumprdr/services/chart.py"
s = open(p).read()
old = '''        _cndl = len(_cbars) >= 12
        hi = max(_vals)
        lo = min(_vals)'''
assert s.count(old) == 1
s = s.replace(old, '''        _cndl = len(_cbars) >= 12
        if _cndl and price_px > 0 and _vals:
            _lc = _vals[-1]
            if _lc > 0 and not (0.8 < _lc / price_px < 1.25):
                _k = price_px / _lc
                _vals = [v * _k for v in _vals]
                _cbars = [(o * _k, hh * _k, ll * _k, c * _k) for (o, hh, ll, c) in _cbars]
        hi = max(_vals)
        lo = min(_vals)''')
open(p, "w").write(s)
print("chart patched")
