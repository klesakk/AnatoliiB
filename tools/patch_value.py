import pathlib
T = pathlib.Path("services/ton_trading.py")
s = T.read_text(encoding="utf-8")
old = "SELL_GAS = 40_000_000\n"
assert s.count(old) == 1, "SELL_GAS"
s = s.replace(old, old + "MIN_SELL_VALUE = 80_000_000\n")
old = '"value": net + SELL_GAS, "slip": slip_bps}'
assert s.count(old) == 1, "value line"
s = s.replace(old, '"value": max(net + SELL_GAS, MIN_SELL_VALUE), "slip": slip_bps}')
T.write_text(s, encoding="utf-8")
print("patched")
