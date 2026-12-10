p = "/opt/pumprdr/services/chart.py"
s = open(p).read()
a = '''    _real = [c for c in cs if not c.get("f")
             and float(c.get("h") or 0) != float(c.get("l") or 0)] or cs'''
assert s.count(a) == 1
s = s.replace(a, '''    _real = [c for c in cs if float(c.get("c") or 0) > 0] or cs''')
open(p, "w").write(s)
print("patched")
