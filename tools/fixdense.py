import re, pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
pat = re.compile(r"        step = \(right - left\) / n\n.*?        _xlabels\(d, data, xs, bot - 15, tf\)", re.S)
assert len(pat.findall(s)) == 1
new = '''        real = [c for c in data if not c.get("f")] or data
        n = len(real)
        step = (right - left) / max(n, 1)
        off = step / 2
        bw = max(3.0, min(step * 0.7, 26))
        vmax = max((c.get("v") or 0) for c in real) or 1.0
        vbot = h - 32
        xs = []
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i2, c in enumerate(real):
            cx = left + i2 * step + off
            xs.append(cx)
            col = green if c["c"] >= c["o"] else red
            hi_y, lo_y = y(c["h"]), y(c["l"])
            t, b = y(max(c["o"], c["c"])), y(min(c["o"], c["c"]))
            body_h = max(b - t, 3.0)
            od.line([(cx, hi_y), (cx, lo_y)], fill=col + (210,), width=2)
            od.rounded_rectangle([cx - bw / 2, t, cx + bw / 2, t + body_h],
                                 radius=min(3.0, bw / 2), fill=col + (255,))
            vh = (c.get("v") or 0) / vmax * volh
            if vh > 0.4:
                od.rectangle([cx - bw / 2, vbot - vh, cx + bw / 2, vbot],
                             fill=(46, 168, 108, 115) if col == green else (200, 70, 90, 105))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        _xlabels(d, real, xs, bot - 15, tf)'''
s = pat.sub(new, s, count=1)
c.write_text(s, encoding="utf-8")
print("dense ok")
