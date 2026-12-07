import re, pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
pat = re.compile(r"        step = \(right - left\) / n\n.*?        _xlabels\(d, data, xs, bot - 15, tf\)", re.S)
assert len(pat.findall(s)) == 1
new = '''        step = (right - left) / n
        off = step / 2
        bw = max(4.0, min(step * 0.66, 26))
        vmax = max((c.get("v") or 0) for c in data) or 1.0
        vbot = h - 32
        xs = []
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i2, c in enumerate(data):
            cx = left + i2 * step + off
            xs.append(cx)
            if c.get("f"):
                od.line([(cx - bw / 2, y(c["c"])), (cx + bw / 2, y(c["c"]))],
                        fill=(96, 108, 126, 190), width=3)
                continue
            col = green if c["c"] >= c["o"] else red
            hi_y, lo_y = y(c["h"]), y(c["l"])
            t, b = y(max(c["o"], c["c"])), y(min(c["o"], c["c"]))
            body_h = max(b - t, 3.0)
            od.line([(cx, hi_y), (cx, lo_y)], fill=col + (215,), width=2)
            od.rounded_rectangle([cx - bw / 2, t, cx + bw / 2, t + body_h],
                                 radius=min(3.0, bw / 2), fill=col + (255,))
            vh = (c.get("v") or 0) / vmax * volh
            if vh > 0.4:
                od.rectangle([cx - bw / 2, vbot - vh, cx + bw / 2, vbot],
                             fill=(46, 168, 108, 120) if col == green else (200, 70, 90, 110))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        _xlabels(d, data, xs, bot - 15, tf)'''
s = pat.sub(new, s, count=1)
c.write_text(s, encoding="utf-8")
print("candles ok")
t = pathlib.Path("tg.py"); g = t.read_text(encoding="utf-8")
a = '''    if m["holders"]:
        rows.append(("Холдеры", "{:,}".format(m["holders"]).replace(",", " ")))'''
assert g.count(a) == 1
g = g.replace(a, '''    rows.append(("Холдеры", "{:,}".format(m["holders"]).replace(",", " ") if m["holders"] else "—"))''', 1)
t.write_text(g, encoding="utf-8")
print("holders ok")
