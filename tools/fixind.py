P = "services/chart.py"
s = open(P, encoding="utf-8").read()
a = "        step = (right - left) / n\n            off = step / 2"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, "        step = (right - left) / n\n        off = step / 2")
open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okind")
