"""Split buy and sell gas with a working margin."""
p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()

a = "DD_GAS = 80_000_000\nDD_FWD = 55_000_000"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, "DD_GAS = 90_000_000\nDD_SELL_GAS = 120_000_000\nDD_FWD = 75_000_000")

a = "    before = have - DD_GAS"
assert s.count(a) == 1, ("before", s.count(a))
s = s.replace(a, "    before = have - DD_SELL_GAS")

a = '''    r = _send(phrase, row["derivation_index"], jw, DD_GAS, body,'''
assert s.count(a) == 1, ("send", s.count(a))
s = s.replace(a, '''    r = _send(phrase, row["derivation_index"], jw, DD_SELL_GAS, body,''')

open(p, "w").write(s)
print("patched")
