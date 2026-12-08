"""Subtract the fixed 0.05 TON gas from buy prices.

Run: ./.venv/bin/python tools/gasfix.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()
a = "                trades.append((ts, vin / jout, vin / 1e9))"
assert s.count(a) == 1, "gas: %d" % s.count(a)
s = s.replace(a, "                if vin > 50_000_000:\n                    trades.append((ts, (vin - 50_000_000) / jout, vin / 1e9))")
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
