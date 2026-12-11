"""Trim DeDust gas to the measured minimum."""
p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()

a = "DD_GAS = 90_000_000\nDD_SELL_GAS = 120_000_000\nDD_FWD = 75_000_000"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, "DD_GAS = 85_000_000\nDD_SELL_GAS = 75_000_000\nDD_FWD = 65_000_000")
open(p, "w").write(s)
print("patched")
