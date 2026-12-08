"""Window the external DEX series by timeframe instead of the whole history.

Run: ./.venv/bin/python tools/window.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

a = '''    t0 = trades[0][0]
    t1 = max(trades[-1][0], int(time.time()))
    if t1 - t0 < n * step:
        t0 = t1 - n * step
'''
assert s.count(a) == 1, "win: %d" % s.count(a)
s = s.replace(a, '''    t1 = max(trades[-1][0], int(time.time()))
    win = n * step
    if len(trades) > 5:
        win = max(win, t1 - trades[-min(20, len(trades))][0])
    t0 = max(trades[0][0], t1 - win)
''')

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
