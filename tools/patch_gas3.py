from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
a = "    value = int(nano) + 110_000_000"
b = "    value = int(nano) + 120_000_000"
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("ok")
