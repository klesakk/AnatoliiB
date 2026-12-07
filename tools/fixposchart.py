import re, pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('''    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-240, -300, w + 240, 300], fill=tuple(int(c * 0.30) for c in acc))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(170)), 0.55)''',
  '''    _qw, _qh = max(1, w // 4), max(1, h // 4)
    glow = Image.new("RGB", (_qw, _qh), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-_qw * 0.24, -_qh * 0.25, _qw * 1.24, _qh * 0.25],
                                 fill=tuple(int(c * 0.30) for c in acc))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(42)).resize((w, h)), 0.55)''')
r('    x0, x1, y0, y1 = 44, 900, 152, 860',
  '    _real = [c for c in cs if not c.get("f")] or cs\n    x0, x1, y0, y1 = 44, 900, 152, 860')
r('    if len(cs) >= 6:', '    if len(_real) >= 6:')
r('        hi, lo = _band(cs)', '        hi, lo = _band(_real)')
pat = re.compile(r"        _n = len\(cs\)\n.*?            d\.rectangle\(\[cx - bw / 2, top, cx \+ bw / 2, bot\], fill=col\)", re.S)
assert len(pat.findall(s)) == 1
new = '''        _n = len(_real)
        step = (x1 - x0) / max(1, _n)
        bw = max(3.0, min(step * 0.72, 24))
        vmax = max((float(c.get("v") or 0) for c in _real), default=0.0) or 1.0
        xs = []
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i2, c in enumerate(_real):
            cx = x1 - (_n - 1 - i2) * step - step / 2
            xs.append(cx)
            cl = float(c["c"])
            o_ = float(c.get("o") or cl)
            h_ = float(c.get("h") or cl)
            l_ = float(c.get("l") or cl)
            col = (52, 226, 130) if cl >= o_ else (240, 88, 72)
            od.line([(cx, _y(h_)), (cx, _y(l_))], fill=col + (210,), width=2)
            top, bot = _y(max(o_, cl)), _y(min(o_, cl))
            if bot - top < 3:
                bot = top + 3
            od.rounded_rectangle([cx - bw / 2, top, cx + bw / 2, bot],
                                 radius=min(3.0, bw / 2), fill=col + (255,))
            vh = float(c.get("v") or 0) / vmax * 44
            if vh > 0.4:
                od.rectangle([cx - bw / 2, y1 - vh, cx + bw / 2, y1],
                             fill=(52, 226, 130, 105) if cl >= o_ else (240, 88, 72, 95))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)'''
s = pat.sub(new, s, count=1)
r('        _xlabels(d, cs, xs, y1 - 14, tf)', '        _xlabels(d, _real, xs, y1 - 14, tf)')
r('        d.line(_pts, fill=acc, width=4, joint="curve")',
  '''        _ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        _od = ImageDraw.Draw(_ov)
        _od.polygon(_pts + [(_pts[-1][0], y1), (_pts[0][0], y1)], fill=acc + (46,))
        _od.line(_pts, fill=acc + (66,), width=12, joint="curve")
        img = Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB")
        d = ImageDraw.Draw(img)
        d.line(_pts, fill=acc, width=4, joint="curve")''')
c.write_text(s, encoding="utf-8")
print("pos chart ok")
