"""Densify gaps harder and draw the price line solid.

Run: ./.venv/bin/python tools/chart_look.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

a = "for g in range(1, min(int(gap), 8)):"
assert s.count(a) == 1, "dens: %d" % s.count(a)
s = s.replace(a, "for g in range(1, min(int(gap), 40)):")

b = '''    for x2 in range(left, right, 14):
        d.line([(x2, ly), (min(x2 + 7, right), ly)], fill=accent, width=1)
'''
assert s.count(b) == 1, "line: %d" % s.count(b)
s = s.replace(b, '''    d.line([(left, ly), (right, ly)], fill=accent, width=1)
''')

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
