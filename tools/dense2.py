"""More history and adaptive bucket count for the external DEX chart.

Run: ./.venv/bin/python tools/dense2.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

a = "    while got < 600 and off < 500:"
assert s.count(a) == 1, "cap: %d" % s.count(a)
s = s.replace(a, "    while got < 1500 and off < 1500:")

b = "    n = max(8, limit)"
assert s.count(b) == 1, "n: %d" % s.count(b)
s = s.replace(b, "    n = min(max(12, len(trades) // 2), max(12, limit))")

c = '''        pad = (hi or 1.0) * 0.0004
        out.append({"t": int(a), "o": o, "h": hi + pad, "l": max(lo - pad, 1e-12),
                    "c": cl, "f": 0 if cl != o else 1})
'''
assert s.count(c) == 1, "pad: %d" % s.count(c)
s = s.replace(c, '''        if hi != lo:
            pad = (hi or 1.0) * 0.0004
            hi += pad
            lo = max(lo - pad, 1e-12)
        out.append({"t": int(a), "o": o, "h": hi, "l": lo,
                    "c": cl, "f": 0 if cl != o else 1})
''')

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
