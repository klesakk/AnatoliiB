"""Draw the close polyline only on very sparse series; label from 4 bars."""
p = "/opt/pumprdr/services/chart.py"
s = open(p).read()

a = "        if _n <= 8:"
assert s.count(a) == 1, ("n", s.count(a))
s = s.replace(a, "        if _n <= 3:")

a = "    n = len(data)\n    if n < 8:\n        return"
assert s.count(a) == 1, ("lbl", s.count(a))
s = s.replace(a, "    n = len(data)\n    if n < 4:\n        return")

open(p, "w").write(s)
print("patched")
