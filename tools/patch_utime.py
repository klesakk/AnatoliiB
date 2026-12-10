p = "services/ton_trading.py"
s = open(p).read()
old = '        if int(t.get("now") or 0) < t0:'
assert s.count(old) == 3, s.count(old)
s = s.replace(old, '        if int(t.get("utime") or 0) < t0:')
open(p, "w").write(s)
print("patched")
