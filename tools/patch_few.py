import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    if not cs and cur and entry:'''
assert s.count(old) == 1, "flag"
s = s.replace(old, '''    _few = len(cs) < 8
    if not cs and cur and entry:''')

old = '''        step = (x1 - x0) / max(1, len(cs) - 1)
        bw = max(3, min(13, int(step * 0.7)))
        for i2, c in enumerate(cs):
            cx = x0 + i2 * step
            o_ = float(c.get("o") or c["c"]); cl = float(c["c"])
            h_ = float(c.get("h") or cl); l_ = float(c.get("l") or cl)
            col = (46, 204, 113) if cl >= o_ else (231, 76, 60)
            d.line([cx, _y(h_), cx, _y(l_)], fill=col, width=2)
            top, bot = _y(max(o_, cl)), _y(min(o_, cl))
            if bot - top < 2:
                bot = top + 2
            d.rectangle([cx - bw / 2, top, cx + bw / 2, bot], fill=col)'''
assert s.count(old) == 1, "candles"
s = s.replace(old, '''        step = (x1 - x0) / max(1, len(cs) - 1)
        if _few:
            pts = [(x0 + _i * step, _y(float(_c["c"]))) for _i, _c in enumerate(cs)]
            d.polygon(pts + [(x1, y1), (x0, y1)],
                      fill=(acc[0] // 4 + 10, acc[1] // 4 + 12, acc[2] // 4 + 16))
            for _i in range(len(pts) - 1):
                d.line([pts[_i], pts[_i + 1]], fill=acc, width=3)
            d.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4], fill=acc)
        else:
            bw = max(3, min(13, int(step * 0.7)))
            for i2, c in enumerate(cs):
                cx = x0 + i2 * step
                o_ = float(c.get("o") or c["c"]); cl = float(c["c"])
                h_ = float(c.get("h") or cl); l_ = float(c.get("l") or cl)
                col = (46, 204, 113) if cl >= o_ else (231, 76, 60)
                d.line([cx, _y(h_), cx, _y(l_)], fill=col, width=2)
                top, bot = _y(max(o_, cl)), _y(min(o_, cl))
                if bot - top < 2:
                    bot = top + 2
                d.rectangle([cx - bw / 2, top, cx + bw / 2, bot], fill=col)''')
P.write_text(s, encoding="utf-8")
print("patched few")
