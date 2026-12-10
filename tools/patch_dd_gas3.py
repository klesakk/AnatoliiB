p = "services/ton_trading.py"
s = open(p).read()
old = "DD_GAS = 120_000_000"
assert s.count(old) == 1
s = s.replace(old, "DD_GAS = 60_000_000")
open(p, "w").write(s)
print("patched")
