import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = "        for _a in range(3):\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, "        for _a in range(2):\n", 1)
b = "            if r.status_code == 429:\n                time.sleep(1.2 * (_a + 1))\n"
assert s.count(b) == 1, ("b", s.count(b))
s = s.replace(b, "            if r.status_code == 429:\n                time.sleep(0.5 * (_a + 1))\n", 1)
c = "        if len(txs) < 100:\n            break\n"
assert s.count(c) == 1, ("c", s.count(c))
s = s.replace(c, "        if len(trades) >= 60 or len(txs) < 100:\n            break\n", 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
