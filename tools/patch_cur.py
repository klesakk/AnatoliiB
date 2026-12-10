p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()
old = '''    t0 = int(time.time()) - 1
    for _j in range(14):'''
print("count", s.count(old))
assert s.count(old) == 2
s = s.replace(old, '''    cur = before
    t0 = int(time.time()) - 1
    for _j in range(14):''')
open(p, "w").write(s)
print("patched")
