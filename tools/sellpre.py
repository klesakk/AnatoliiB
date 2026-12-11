from pathlib import Path
g = Path("tg.py").read_text(encoding="utf-8").splitlines()
for i in range(4630, 4700):
    print(f"{i:5d} {g[i - 1]}")
t = Path("services/ton_trading.py").read_text(encoding="utf-8").splitlines()
print("\n== 1050-1080 ==")
for i in range(1050, 1081):
    print(f"{i:5d} {t[i - 1]}")
