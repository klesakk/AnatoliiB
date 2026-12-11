"""Halve DeDust gas: 0.06 per swap, 0.05 forward inside the jetton transfer."""
p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()

a = "DD_GAS = 90_000_000"
assert s.count(a) == 1, ("gas", s.count(a))
s = s.replace(a, "DD_GAS = 60_000_000\nDD_FWD = 50_000_000")

a = '    body = _transfer(jv, amt, row["address"], DD_GAS, payload)'
assert s.count(a) == 1, ("fwd", s.count(a))
s = s.replace(a, '    body = _transfer(jv, amt, row["address"], DD_FWD, payload)')

a = "    before = have - (DD_GAS + 50_000_000)"
assert s.count(a) == 1, ("before", s.count(a))
s = s.replace(a, "    before = have - DD_GAS")

a = '''    r = _send(phrase, row["derivation_index"], jw, DD_GAS + 50_000_000, body,'''
assert s.count(a) == 1, ("send", s.count(a))
s = s.replace(a, '''    r = _send(phrase, row["derivation_index"], jw, DD_GAS, body,''')

open(p, "w").write(s)
print("patched")
