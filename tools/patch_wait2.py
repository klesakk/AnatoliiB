p = "services/ton_trading.py"
s = open(p).read()
old = "        if cur < have - 1_000_000:"
assert s.count(old) == 2, s.count(old)
s = s.replace(old, "        if cur < have - 1_000_000 or cur > have + 1_000_000:")
open(p, "w").write(s)
print("patched")
