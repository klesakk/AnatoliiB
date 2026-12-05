from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
a = "    value = int(nano) + 130_000_000"
b = "    value = int(nano) + 90_000_000"
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("ok")
