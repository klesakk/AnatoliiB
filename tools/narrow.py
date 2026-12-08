"""Narrower bars and always-present wicks on the token card.

Run: ./.venv/bin/python tools/narrow.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

a = "bw = max(3.0, min(step * 0.7, 34))"
n = s.count(a)
assert n == 2, "bw: %d" % n
s = s.replace(a, "bw = max(2.0, min(step * 0.5, 16))")

b = '''        if hi != lo:
            pad = (hi or 1.0) * 0.0004
            hi += pad
            lo = max(lo - pad, 1e-12)
'''
assert s.count(b) == 1, "pad: %d" % s.count(b)
s = s.replace(b, '''        pad = (hi or 1.0) * 0.0005
        hi += pad
        lo = max(lo - pad, 1e-12)
''')

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
