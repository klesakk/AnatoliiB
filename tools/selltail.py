from pathlib import Path
t = Path("services/ton_trading.py").read_text(encoding="utf-8").splitlines()
print("== 1950-1968 ==")
for i in range(1950, len(t) + 1):
    print(f"{i:5d} {t[i - 1]}")
