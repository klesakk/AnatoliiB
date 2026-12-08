"""Fixed dense bar count for the external DEX series.

Run: ./.venv/bin/python tools/n44.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()
a = "    n = min(max(12, len(trades)), max(12, limit))"
assert s.count(a) == 1, "n: %d" % s.count(a)
s = s.replace(a, "    n = min(44, max(12, limit))")
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
