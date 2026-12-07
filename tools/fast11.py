import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('_MODEL_C: dict = {}', '''_MODEL_C: dict = {}
_SH_C: dict = {}
_MSK_C: dict = {}
_VG_C: dict = {}
_DK_C: dict = {}


def _dark(w: int, h: int):
    key = (w, h)
    hit = _DK_C.get(key)
    if hit is None:
        hit = Image.new("RGB", (w, h), (3, 5, 9))
        _DK_C[key] = hit
    return hit


def _shadow(w: int, h: int):
    key = (w, h)
    hit = _SH_C.get(key)
    if hit is not None:
        return hit
    im = Image.new("RGBA", (w, h), (3, 5, 9, 0))
    dr = ImageDraw.Draw(im)
    for x in range(min(640, w)):
        dr.line([(x, 0), (x, h)], fill=(3, 5, 9, int(232 * (1 - x / 640.0) ** 1.7)))
    if len(_SH_C) > 6:
        _SH_C.clear()
    _SH_C[key] = im
    return im


def _mask(w: int, h: int):
    key = (w, h)
    hit = _MSK_C.get(key)
    if hit is not None:
        return hit
    im = Image.new("L", (w, h), 255)
    dr = ImageDraw.Draw(im)
    for x in range(230):
        dr.line([(x, 0), (x, h)], fill=int(255 * (x / 230.0) ** 1.5))
    for y in range(260):
        dr.line([(0, h - 1 - y), (w, h - 1 - y)], fill=int(255 * (y / 260.0) ** 1.5))
    if len(_MSK_C) > 6:
        _MSK_C.clear()
    _MSK_C[key] = im
    return im


def _vgrad(w: int, h: int):
    key = (w, h)
    hit = _VG_C.get(key)
    if hit is not None:
        return hit
    g = Image.linear_gradient("L").resize((w, h)).point(lambda v: 255 - int(v * 0.26))
    m = g.point(lambda v: int(v * 0.72))
    if len(_VG_C) > 6:
        _VG_C.clear()
    _VG_C[key] = m
    return m''')
r('''    sh = Image.new("RGBA", (w, h), (3, 5, 9, 0))
    sd = ImageDraw.Draw(sh)
    for x in range(640):
        sd.line([(x, 0), (x, h)], fill=(3, 5, 9, int(232 * (1 - x / 640.0) ** 1.7)))
    img = Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB")''',
  '    img = Image.alpha_composite(img.convert("RGBA"), _shadow(w, h)).convert("RGB")')
r('''            mask = Image.new("L", (mw, mh), 255)
            md = ImageDraw.Draw(mask)
            for x in range(230):
                md.line([(x, 0), (x, mh)], fill=int(255 * (x / 230.0) ** 1.5))
            for y in range(260):
                md.line([(0, mh - 1 - y), (mw, mh - 1 - y)], fill=int(255 * (y / 260.0) ** 1.5))
            img.paste(mi, (w - mw, 148), mask)''',
  '            img.paste(mi, (w - mw, 148), _mask(mw, mh))')
r('''    grad = Image.linear_gradient("L").resize((w, h)).point(lambda v: 255 - int(v * 0.26))
    img = Image.composite(Image.new("RGB", (w, h), (3, 5, 9)), img, grad.point(lambda v: int(v * 0.72)))''',
  '    img = Image.composite(_dark(w, h), img, _vgrad(w, h))')
c.write_text(s, encoding="utf-8")
print("chart ok")
t = pathlib.Path("tg.py"); g = t.read_text(encoding="utf-8")
a = '            if f.endswith(".png") and now - os.path.getmtime(p) > max_age:'
assert g.count(a) == 1
g = g.replace(a, '            if f.endswith((".png", ".jpg")) and now - os.path.getmtime(p) > max_age:', 1)
b = '    _INFO_C[mint] = (time.time(), v)\n    return v'
assert g.count(b) == 1
g = g.replace(b, '    if len(_CARD_C) > 200:\n        _CARD_C.clear()\n' + b, 1)
t.write_text(g, encoding="utf-8")
print("tg ok")
