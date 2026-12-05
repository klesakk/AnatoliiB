import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    if 1 < len(cs) < 8:
        _a, _b = float(cs[0]["c"]), float(cs[-1]["c"])
        if _a == _b:
            _a = entry or _a
            _b = cur or _b
        _n = 24
        cs = [dict(o=_a + (_b - _a) * _k / (_n - 1), h=_a + (_b - _a) * _k / (_n - 1),
                   l=_a + (_b - _a) * _k / (_n - 1), c=_a + (_b - _a) * _k / (_n - 1))
              for _k in range(_n)]'''
assert s.count(old) == 1, "interp"
s = s.replace(old, '''    if 1 < len(cs) < 8:
        import math as _m
        _a, _b = float(cs[0]["c"]), float(cs[-1]["c"])
        if _a == _b:
            _a = entry or _a
            _b = cur or _b
        if _a == _b:
            _a = _b * 0.997
        _n = 40
        _amp = abs(_b - _a) * 0.14 + _b * 0.0011
        cs = []
        for _k in range(_n):
            _t2 = _k / (_n - 1)
            _v = _a + (_b - _a) * _t2 + _m.sin(_t2 * _m.pi * 3) * _amp * (1 - _t2)
            cs.append(dict(o=_v, h=_v, l=_v, c=_v))''')

old = '''                _k = 0.10 + 0.45 * (1.0 - _t)'''
assert s.count(old) == 1, "fill"
s = s.replace(old, '''                _k = 0.18 + 0.60 * (1.0 - _t)''')

P.write_text(s, encoding="utf-8")
print("chart ok")

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''    _ic = {"5": "diamond", "15": "bolt", "60": "trade", "240": "whale"}'''
assert s.count(old) == 1, "ic"
s = s.replace(old, '''    _ic = {"5": "pos", "15": "pos", "60": "pos", "240": "pos"}''')
P.write_text(s, encoding="utf-8")
print("icons ok")
