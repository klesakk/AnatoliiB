import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''    if 1 < len(cs) < 8:'''
assert s.count(old) == 1, "sp"
s = s.replace(old, '''    _sparse = len(cs) < 4
    if 1 < len(cs) < 8:''')
old = '''        if _few:
            pts = [(x0 + _i * step, _y(float(_c["c"]))) for _i, _c in enumerate(cs)]
            d.polygon(pts + [(x1, y1), (x0, y1)],
                      fill=(acc[0] // 4 + 10, acc[1] // 4 + 12, acc[2] // 4 + 16))
            for _i in range(len(pts) - 1):
                d.line([pts[_i], pts[_i + 1]], fill=acc, width=3)
            d.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4], fill=acc)'''
assert s.count(old) == 1, "few"
new = '''        if _few:
            pts = [(x0 + _i * step, _y(float(_c["c"]))) for _i, _c in enumerate(cs)]
            _top = min(p[1] for p in pts)
            _yy = int(_top)
            while _yy < y1:
                _t = (_yy - _top) / max(1.0, y1 - _top)
                _k = 0.05 + 0.26 * (1.0 - _t)
                d.rectangle([x0, _yy, x1, min(y1, _yy + 6)],
                            fill=(int(acc[0] * _k) + 5, int(acc[1] * _k) + 7, int(acc[2] * _k) + 9))
                _yy += 6
            for _gx in range(x0 + 60, x1, 120):
                for _gy in range(y0, y1, 12):
                    d.line([_gx, _gy, _gx, _gy + 6], fill="#141c26", width=1)
            for _i in range(len(pts) - 1):
                d.line([pts[_i], pts[_i + 1]], fill=(acc[0] // 2, acc[1] // 2, acc[2] // 2), width=9)
            for _i in range(len(pts) - 1):
                d.line([pts[_i], pts[_i + 1]], fill=acc, width=4)
            d.ellipse([pts[-1][0] - 7, pts[-1][1] - 7, pts[-1][0] + 7, pts[-1][1] + 7],
                      outline=acc, width=3)
            d.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3], fill=acc)
            if _sparse:
                d.text((x0 + 12, y0 + 12), "мало данных · свечи собираются",
                       font=_f(16), fill=soft)'''
s = s.replace(old, new)
P.write_text(s, encoding="utf-8")
print("ok")
