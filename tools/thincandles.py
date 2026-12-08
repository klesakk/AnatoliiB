#!/usr/bin/env python3
"""График: порог истории 12, свечи вместо линии, бейдж вместо центральной плашки."""
import pathlib, subprocess

P = pathlib.Path("services/chart.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

def sub(old, new, tag):
    global src
    if new in src:
        print("уже есть:", tag); return
    n = src.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new, 1)
    print("вставлено:", tag)

sub('''               and float(c.get("h") or 0) != float(c.get("l") or 0)) < 6''',
    '''               and float(c.get("h") or 0) != float(c.get("l") or 0)) < 12''',
    "порог 12")

sub('''    if thin:
        step = (right - left) / max(n - 1, 1)
        pts = [(left + i2 * step, y(c["c"])) for i2, c in enumerate(data)]
        if n == 1:
            pts = [((left + right) / 2, y(data[0]["c"]))]
        if len(pts) > 1:
            d.polygon(pts + [(pts[-1][0], bot), (pts[0][0], bot)], fill=(24, 36, 30))
            d.line(pts, fill=accent_d, width=6, joint="curve")
            d.line(pts, fill=accent, width=3, joint="curve")
        for px0, py0 in pts:
            d.ellipse([px0 - 5, py0 - 5, px0 + 5, py0 + 5], fill=accent)''',
'''    if thin:
        real = data
        n = len(real)
        step = (right - left) / max(n, 1)
        off = step / 2
        bw = max(3.0, min(step * 0.7, 34))
        vmax = max((c.get("v") or 0) for c in real) or 1.0
        vbot = h - 32
        xs = []
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i2, c in enumerate(real):
            cx = left + i2 * step + off
            xs.append(cx)
            col = green if c["c"] >= c["o"] else red
            od.line([(cx, y(c["h"])), (cx, y(c["l"]))], fill=col + (200,), width=2)
            t2 = y(max(c["o"], c["c"]))
            b2 = y(min(c["o"], c["c"]))
            od.rounded_rectangle([cx - bw / 2, t2, cx + bw / 2, t2 + max(b2 - t2, 3.0)],
                                 radius=min(3.0, bw / 2), fill=col + (170,))
            vh = (c.get("v") or 0) / vmax * volh
            if vh > 0.4:
                od.rectangle([cx - bw / 2, vbot - vh, cx + bw / 2, vbot],
                             fill=(46, 168, 108, 90) if col == green else (200, 70, 90, 80))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        _xlabels(d, real, xs, bot - 15, tf)''',
"свечи при недоборе")

sub('''    if thin:
        msg = "мало данных · свечи собираются"
        tw = d.textlength(msg, font=_f(17, True))
        cx0 = (left + right) / 2 - tw / 2
        cy0 = (top + bot) / 2
        d.rounded_rectangle([cx0 - 18, cy0 - 19, cx0 + tw + 18, cy0 + 19], 10, fill=(10, 14, 20))
        d.text((cx0, cy0 - 10), msg, font=_f(17, True), fill=(150, 162, 178))''',
'''    if thin:
        msg = "мало данных · свечи собираются"
        tw = d.textlength(msg, font=_f(13, True))
        d.rounded_rectangle([left, top + 4, left + tw + 22, top + 30], 8, fill=(10, 14, 20))
        d.text((left + 11, top + 17), msg, font=_f(13, True), fill=(150, 162, 178), anchor="lm")''',
"бейдж вместо плашки")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
