import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = "        out = []\n        prev = 0.0\n        b = start\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, "        out = []\n        prev = float(buckets[keys[0]][0])\n        b = start\n", 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
