"""Token card: real bars only, connected by a line."""
p = "/opt/pumprdr/services/chart.py"
s = open(p).read()

a = '''        real = [c for c in data if float(c.get("h") or 0) > 0] or data'''
assert s.count(a) == 1, ("real", s.count(a))
s = s.replace(a, '''        real = _rl''')

a = '''    last = data[-1]
    ly = min(max(y(last["c"]), top + 14), bot - 14)'''
assert s.count(a) == 1, ("join", s.count(a))
s = s.replace(a, '''    if len(real) > 1:
        _pl = [(xs[_j5], y(_c5["c"])) for _j5, _c5 in enumerate(real)]
        d.line(_pl, fill=accent, width=2)
    last = data[-1]
    ly = min(max(y(last["c"]), top + 14), bot - 14)''')
open(p, "w").write(s)
print("patched")
