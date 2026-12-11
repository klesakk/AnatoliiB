"""Probe the sell latency path: blocking call, payout polling, card build."""
from pathlib import Path

t = Path("services/ton_trading.py").read_text(encoding="utf-8").splitlines()
print("== ton_trading.py lines:", len(t))
for i, ln in enumerate(t, 1):
    if any(k in ln for k in ("sleep", "range(", "_dd_paid", "_dd_refund",
                             "def sell", "def _dd_", "utime")):
        print(f"{i:5d} {ln}")

g = Path("tg.py").read_text(encoding="utf-8").splitlines()
print("\n== tg.py 4690-4780 ==")
for i in range(4690, 4781):
    print(f"{i:5d} {g[i - 1]}")
