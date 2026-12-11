from pathlib import Path
t = Path("services/ton_trading.py").read_text(encoding="utf-8").splitlines()
print("== 1788-1870 ==")
for i in range(1788, 1871):
    print(f"{i:5d} {t[i - 1]}")
