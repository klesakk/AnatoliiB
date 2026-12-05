from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")
a = '            _b = _fetch(pool, _sub, limit * _k, net)'
b = '            _b = candles(pool, _sub, limit * _k, net) if _sub == "240" else _fetch(pool, _sub, limit * _k, net)'
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
