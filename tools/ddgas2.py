"""Raise DeDust gas to a working margin."""
p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()

a = "DD_GAS = 60_000_000\nDD_FWD = 50_000_000"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, "DD_GAS = 80_000_000\nDD_FWD = 55_000_000")
open(p, "w").write(s)
print("patched")
