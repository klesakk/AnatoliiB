"""Dense window only on liquid series; fills drawn narrow with a close line."""
c = "/opt/pumprdr/services/chart.py"
s = open(c).read()

a = '''        keys = sorted(buckets)
        end = keys[-1]
        start = max(keys[0], end - (limit - 1) * st)'''
assert s.count(a) == 1, ("win", s.count(a))
s = s.replace(a, '''        keys = sorted(buckets)
        if len(keys) >= 12:
            end = max(keys[-1], int(time.time()) - int(time.time()) % st)
            start = end - (limit - 1) * st
        else:
            end = keys[-1]
            start = max(keys[0], end - (limit - 1) * st)''')

a = '''    _rl = [c for c in data if not c.get("f")
           and float(c.get("h") or 0) != float(c.get("l") or 0)] or data'''
assert s.count(a) == 1, ("rl", s.count(a))
s = s.replace(a, "    _rl = data")

a = '''    _real = [c for c in cs if not c.get("f")
             and float(c.get("h") or 0) != float(c.get("l") or 0)] or cs'''
assert s.count(a) == 1, ("real", s.count(a))
s = s.replace(a, '''    _real = [c for c in cs if float(c.get("c") or 0) > 0] or cs''')

a = "    if len(_rv) >= 1:"
assert s.count(a) == 1, ("thr", s.count(a))
s = s.replace(a, "    if len(_real) >= 4:")

a = "        bw = max(3.0, min(step * 0.72, 40))"
assert s.count(a) == 1, ("bw", s.count(a))
s = s.replace(a, "        bw = max(2.0, min(step * 0.62, 13))")

a = "        if _n <= 3:"
assert s.count(a) == 1, ("line", s.count(a))
s = s.replace(a, "        if _n >= 1:")
open(c, "w").write(s)
print("patched")
