import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = '    if net == "ton" and _is_master(pool):\n'
assert s.count(a) == 1, ("a", s.count(a))
b = ('    if net == "ton":\n'
     '        _g0 = _gt_ohlcv(pool, tf, limit)\n'
     '        if _g0:\n'
     '            _CACHE[key] = (time.time(), _g0)\n'
     '            return _g0\n'
     + a)
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
