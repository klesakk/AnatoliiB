import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
a = "SELL_GAS = 62_000_000\nMIN_SELL_VALUE = 74_000_000\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, "SELL_GAS = 45_000_000\nMIN_SELL_VALUE = 45_000_000\n", 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
