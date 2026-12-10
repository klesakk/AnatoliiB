"""Restore the chart look: real bars only, natural window, wide bodies."""
p = "/opt/pumprdr/services/chart.py"
s = open(p).read()

a = """        end = max(keys[-1], int(time.time()) - int(time.time()) % st)
        start = end - (limit - 1) * st"""
assert s.count(a) == 1, ("win", s.count(a))
s = s.replace(a, """        end = keys[-1]
        start = max(keys[0], end - (limit - 1) * st)""")

a = '    _real = [c for c in cs if float(c.get("c") or 0) > 0] or cs'
assert s.count(a) == 1, ("real", s.count(a))
s = s.replace(a, '''    _real = [c for c in cs if not c.get("f")
             and float(c.get("h") or 0) != float(c.get("l") or 0)] or cs''')

a = "    if len(_real) >= 4:"
assert s.count(a) == 1, ("thr", s.count(a))
s = s.replace(a, "    if len(_rv) >= 2:")

a = "        bw = max(3.0, min(step * 0.62, 13))"
assert s.count(a) == 1, ("bw", s.count(a))
s = s.replace(a, "        bw = max(3.0, min(step * 0.72, 40))")

open(p, "w").write(s)
print("chart restored")
