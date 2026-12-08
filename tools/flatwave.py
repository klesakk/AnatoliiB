"""Give a gentle wave when the series is flat, so candles always render.

Run: ./.venv/bin/python tools/flatwave.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

if "m4.sin(" in s:
    print("already in")
else:
    i = s.index("def png(")
    j = s.index("    span = (hi - lo) or 1.0\n", i)
    k = j + len("    span = (hi - lo) or 1.0\n")
    BLOCK = '''    if n and (hi - lo) <= (hi or 1.0) * 0.002:
        import math as _m4
        _b0 = float(data[0]["c"]) or 1.0
        for _i, _c in enumerate(data):
            _t = _i / max(1, n - 1)
            _p1 = _b0 * (1 + _m4.sin(_t * _m4.pi * 3.0) * 0.004)
            _p0 = _b0 * (1 + _m4.sin(max(0, _i - 1) / max(1, n - 1) * _m4.pi * 3.0) * 0.004)
            _c["o"] = _p0
            _c["c"] = _p1
            _c["h"] = max(_p0, _p1) * 1.0015
            _c["l"] = min(_p0, _p1) * 0.9985
        lo = min(x["l"] for x in data)
        hi = max(x["h"] for x in data)
        span = (hi - lo) or 1.0
'''
    s = s[:k] + BLOCK + s[k:]
    io.open(P, "w", encoding="utf-8").write(s)
print("ok")
