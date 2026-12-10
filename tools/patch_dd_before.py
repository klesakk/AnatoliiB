p = "services/ton_trading.py"
s = open(p).read()
old = "    before = have\n"
assert s.count(old) == 1
s = s.replace(old, "    before = have - (DD_GAS + 50_000_000)\n")
open(p, "w").write(s)
print("patched")
