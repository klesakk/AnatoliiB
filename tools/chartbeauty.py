"""Real bars for scale and bodies; wave on sparse model charts."""
c = "/opt/pumprdr/services/chart.py"
s = open(c).read()

a = '''    _rl = data
    lo = min(float(c["l"]) for c in _rl)
    hi = max(float(c["h"]) for c in _rl)'''
assert s.count(a) == 1, ("scale", s.count(a))
s = s.replace(a, '''    _rl = [c for c in data if not c.get("f")
           and float(c.get("h") or 0) != float(c.get("l") or 0)] or data
    lo = min(float(c["l"]) for c in _rl)
    hi = max(float(c["h"]) for c in _rl)''')

a = '''    if thin:
        real = data'''
assert s.count(a) == 1, ("thin", s.count(a))
s = s.replace(a, '''    if thin:
        real = _rl''')

a = '''        _flat = (not vals) or (max(vals) - min(vals)) <= max(vals) * 0.0015
        if _flat and not _cndl:'''
assert s.count(a) == 1, ("flat", s.count(a))
s = s.replace(a, '''        _flat = ((not vals) or (max(vals) - min(vals)) <= max(vals) * 0.0015
                 or len(vals) < 8)
        if _flat and not _cndl:''')
open(c, "w").write(s)
print("patched")
