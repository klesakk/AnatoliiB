from pathlib import Path
g = Path("tg.py").read_text(encoding="utf-8").splitlines()
for i in range(4650, 4696):
    print(f"{i:5d} {g[i-1]!r}")
