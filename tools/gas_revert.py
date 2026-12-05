from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
s = s.replace("    value = int(nano) + 120_000_000",
              "    value = int(nano) + 130_000_000")
p.write_text(s, encoding="utf-8")
print("revert 130")
