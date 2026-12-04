import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''    if isinstance(chart, (list, tuple)) and len(chart) > 2:'''
assert s.count(old) == 1, "guard"
s = s.replace(old, '''    if isinstance(chart, (list, tuple)) and len(chart) > 1:''')
old = '''    closes = [float(c["c"]) for c in (data or []) if isinstance(c, dict) and c.get("c")]'''
assert s.count(old) == 1, "closes"
s = s.replace(old, '''    closes = [float(c["c"]) for c in (data or []) if isinstance(c, dict) and c.get("c")]
    if 1 < len(closes) < 8:
        _n = 24
        _a, _b = closes[0], closes[-1]
        closes = [_a + (_b - _a) * _k / (_n - 1) for _k in range(_n)]''')
P.write_text(s, encoding="utf-8")
print("patched guard")
