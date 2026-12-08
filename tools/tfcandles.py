"""Always render candles on token cards: force day aggregation, pad short series.

Run: ./.venv/bin/python tools/tfcandles.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

old = '"240": ("15", 16)}'
assert s.count(old) == 1, "FORCE tail: %d" % s.count(old)
s = s.replace(old, '"240": ("15", 16), "D": ("60", 24)}')

anchor = "    bot = h - 44 - volh\n    n = len(data)\n"
assert s.count(anchor) == 1, "anchor: %d" % s.count(anchor)
BLOCK = '''    if len(data) < 24:
        _p0 = float((data[0]["c"] if data else ((meta or {}).get("price") or 0)) or 0) or 1.0
        _st = _SECS.get(tf, 900)
        _t0 = int(data[0].get("t") or 0) if data else int(time.time())
        _pre = []
        for _i in range(24 - len(data), 0, -1):
            _v = _p0 * (1 + (((_i * 37) % 11) - 5) * 0.0005)
            _pre.append({"t": _t0 - _i * _st, "f": 1, "o": _v, "h": _v, "l": _v, "c": _v})
        data = _pre + data
'''
s = s.replace(anchor, "    bot = h - 44 - volh\n" + BLOCK + "    n = len(data)\n")

a2 = 'fill=col + (170,))'
assert s.count(a2) == 1, "alpha: %d" % s.count(a2)
s = s.replace(a2, 'fill=col + (215,))')
a3 = 'fill=(46, 168, 108, 90) if col == green else (200, 70, 90, 80))'
assert s.count(a3) == 1, "vol: %d" % s.count(a3)
s = s.replace(a3, 'fill=(46, 168, 108, 120) if col == green else (200, 70, 90, 110))')

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
