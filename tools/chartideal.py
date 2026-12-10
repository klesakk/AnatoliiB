"""Sparse series draw real candles and a real line instead of a fake wave."""
c = "/opt/pumprdr/services/chart.py"
s = open(c).read()

a = "    if len(_rv) >= 12:"
assert s.count(a) == 1, ("thr", s.count(a))
s = s.replace(a, "    if len(_real) >= 2:")

a = "        _flat = (not vals) or (max(vals) - min(vals)) <= max(vals) * 0.0015"
assert s.count(a) == 1, ("flat", s.count(a))
s = s.replace(a, "        _flat = ((not vals) or len(vals) < 8\n"
                 "                 or (max(vals) - min(vals)) <= max(vals) * 0.0015)")

a = "        if len(vals) > 2:"
assert s.count(a) == 1, ("len", s.count(a))
s = s.replace(a, "        if len(vals) >= 2:")
open(c, "w").write(s)
print("patched")
