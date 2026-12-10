import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = "_stale = time.time() - _CHART_AT.get(pid, 0) >= 12\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, "_stale = time.time() - _CHART_AT.get(pid, 0) >= 45\n", 1)
b = "    hit = _METRICS.get(key)\n    if hit and time.time() - hit[0] < 10:\n        return hit[1]\n"
assert s.count(b) == 1, ("b", s.count(b))
s = s.replace(b, "    hit = _METRICS.get(key)\n    if hit and time.time() - hit[0] < 30:\n        return hit[1]\n", 1)
c = "    if _hitm and time.time() - _hitm[0] < 90:\n"
assert s.count(c) == 1, ("c", s.count(c))
s = s.replace(c, "    if _hitm and time.time() - _hitm[0] < 60:\n", 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
