import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = "    for pg in range(6):\n        r = None\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, "    for pg in range(3):\n        r = None\n", 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
