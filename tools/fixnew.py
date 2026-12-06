P = "services/chart.py"
s = open(P, encoding="utf-8").read()

B = '''    elif _a > 0 or _b > 0 or cs:
        _vals = [float(c["c"]) for c in cs if float(c.get("c") or 0) > 0]
        if len(_vals) < 2:
            _vals = _vals or [v for v in (_a, _b) if v > 0] or [1.0]
            _vals = [_vals[0] * 0.998, _vals[-1]]
        hi = max(_vals)
        lo = min(_vals)
        if hi - lo <= (hi or 1.0) * 0.004:
            _p = (hi or 1.0) * 0.01
            hi += _p
            lo -= _p
        pad = (hi - lo) * 0.25
        hi += pad
        lo -= pad

        def _y(v):
            t = (float(v) - lo) / ((hi - lo) or 1.0)
            return y1 - max(0.0, min(1.0, t)) * (y1 - y0)
        for k in range(4):
            gy = y0 + (y1 - y0) * k / 3
            for gx in range(x0, x1, 16):
                d.line([gx, gy, gx + 9, gy], fill="#161e29", width=1)
            d.text((x1 + 26, gy - 8), _px(hi - (hi - lo) * k / 3), font=_f(15), fill=(96, 108, 124))
        _nv = len(_vals)
        _st = (x1 - x0) / max(1, _nv - 1)
        _pts = [(x0 + _i * _st, _y(_v)) for _i, _v in enumerate(_vals)]
        d.line(_pts, fill=acc, width=4, joint="curve")
        for _p2 in _pts[-2:]:
            d.ellipse([_p2[0] - 4, _p2[1] - 4, _p2[0] + 4, _p2[1] + 4], fill=acc)
        if _a > 0:
            _ey = _y(_a)
            for gx in range(x0, x1, 16):
                d.line([gx, _ey, gx + 8, _ey], fill=(255, 255, 255, 160), width=2)
            d.text((x0 + 6, _ey - 19), "\u0432\u0445\u043e\u0434", font=_f(15, True), fill=white, anchor="la")
        if _b > 0:
            _py = _y(_b)
            if _a > 0 and abs(_py - _y(_a)) < 30:
                _py = _y(_a) - 30 if _py <= _y(_a) else _y(_a) + 30
                _py = min(max(_py, y0 + 16), y1 - 16)
            l2 = _px(_b)
            t2 = d.textlength(l2, font=_f(17, True))
            d.rounded_rectangle([x1 - t2 - 22, _py - 14, x1 - 6, _py + 14], radius=6, fill=acc)
            d.text((x1 - t2 - 16, _py - 11), l2, font=_f(17, True), fill=(8, 11, 16))
        d.text((x0 + 12, y0 + 12), "\u043c\u0430\u043b\u043e \u0434\u0430\u043d\u043d\u044b\u0445 \u00b7 \u0441\u0432\u0435\u0447\u0438 \u0441\u043e\u0431\u0438\u0440\u0430\u044e\u0442\u0441\u044f", font=_f(16), fill=soft)
        d.line([x0, y1, x1, y1], fill="#1b2230")'''

i = s.index("    elif _a > 0 and _b > 0:")
j = s.index("    else:\n        d.text((w / 2, 380)", i)
s = s[:i] + B + "\n" + s[j:]

a2 = "    if len(cs) >= 2:\n        hi, lo = _band(cs)"
assert s.count(a2) == 1, s.count(a2)
s = s.replace(a2, "    if len(cs) >= 6:\n        hi, lo = _band(cs)")

a3 = "    if isinstance(chart, (list, tuple)) and len(chart) > 1:"
assert s.count(a3) == 1, s.count(a3)
s = s.replace(a3, "    if isinstance(chart, (list, tuple)) and len(chart) > 0:")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("oknew")
