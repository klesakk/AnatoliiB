import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = ('    if net == "ton" and _is_master(pool):\n'
     '        data = _dex_candles(pool, tf, limit)\n'
     '        if data:\n'
     '            _CACHE[key] = (time.time(), data)\n'
     '            return data\n'
     '        return hit[1] if hit and hit[1] else []\n')
assert s.count(a) == 1, ("a", s.count(a))
b = ('    if net == "ton" and _is_master(pool):\n'
     '        data = _dex_candles(pool, tf, limit)\n'
     '        if data:\n'
     '            _CACHE[key] = (time.time(), data)\n'
     '            return data\n'
     '        if hit and hit[1]:\n'
     '            return hit[1]\n')
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
