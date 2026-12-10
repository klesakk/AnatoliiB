p = "services/ton_trading.py"
s = open(p).read()
old = "DD_GAS = 120_000_000"
assert s.count(old) == 1
s = s.replace(old, "DD_GAS = 25_000_000")
old = "jw, DD_GAS + 50_000_000, body,"
assert s.count(old) == 1
s = s.replace(old, "jw, DD_GAS + 15_000_000, body,")
open(p, "w").write(s)
print("patched")
