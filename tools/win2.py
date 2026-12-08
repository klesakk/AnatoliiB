"""Anchor the external DEX series to the trades, not to now.

Run: ./.venv/bin/python tools/win2.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

a = '''    t1 = max(trades[-1][0], int(time.time()))
    win = n * step
    if len(trades) > 5:
        win = max(win, t1 - trades[-min(20, len(trades))][0])
    t0 = max(trades[0][0], t1 - win)
'''
assert s.count(a) == 1, "win: %d" % s.count(a)
s = s.replace(a, '''    t0 = trades[0][0]
    t1 = trades[-1][0]
    if t1 <= t0:
        t1 = t0 + n * step
    t1 += int((t1 - t0) * 0.05) + step
''')

b = "    n = min(max(12, len(trades) // 2), max(12, limit))"
assert s.count(b) == 1, "n: %d" % s.count(b)
s = s.replace(b, "    n = min(max(12, len(trades)), max(12, limit))")

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
