import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = '    u = _GTF.get(tf)\n    if not u:\n        return []\n'
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, '    u = _GTF.get(tf)\n    if not u or pool.startswith("0:"):\n        return []\n', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
