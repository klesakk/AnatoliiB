"""Use every bar when computing the y-range.

Run: ./.venv/bin/python tools/rangeall.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()
a = '    _rl = [c for c in data if not c.get("f")] or data\n'
assert s.count(a) == 1, "rl: %d" % s.count(a)
s = s.replace(a, "    _rl = data\n")
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
