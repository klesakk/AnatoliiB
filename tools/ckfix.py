import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = "        _CHART.pop(pid, None)\n        _CHART_AT.pop(pid, None)\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, '        _CHART.pop("c:%d" % pid, None)\n        _CHART_AT.pop("c:%d" % pid, None)\n', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
