P = "tg.py"
s = open(P, encoding="utf-8").read()
a = '    if not path and len(m["ohlc"] or []) >= 2:'
assert s.count(a) == 1, s.count(a)
s = s.replace(a, "    if not path:")
open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okcard")
