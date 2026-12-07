import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('def pos_png(pnl_pct: float,', '''_MODEL_C: dict = {}


def _model_cov(path: str, w: int, h: int):
    key = (path, w, h)
    hit = _MODEL_C.get(key)
    if hit is not None:
        return hit
    im = _cover(Image.open(path).convert("RGB"), w, h)
    if len(_MODEL_C) > 24:
        _MODEL_C.clear()
    _MODEL_C[key] = im
    return im


def pos_png(pnl_pct: float,''')
r('''            mi = Image.open(mp).convert("RGB")
            mw, mh = 470, 1010
            mi = _cover(mi, mw, mh)''',
  '''            mw, mh = 470, 1010
            mi = _model_cov(mp, mw, mh)''')
r('''        _p = _model()
        if _p:
            _src = Image.open(_p).convert("RGB")''',
  '''        _p = _model()
        if _p:
            _src = _model_cov(_p, w, h)''')
r('            bg = _cover(_src, w, h)', '            bg = _src')
r('''    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-120, 300, 640, 620], fill=tuple(int(c * 0.55) for c in acc))
    img = Image.blend(img, Image.blend(img, glow.filter(ImageFilter.GaussianBlur(120)), 0.5), 0.55)''',
  '''    _qw, _qh = max(1, w // 4), max(1, h // 4)
    glow = Image.new("RGB", (_qw, _qh), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-_qw * 0.12, _qh * 0.30, _qw * 0.64, _qh * 0.62],
                                 fill=tuple(int(c * 0.55) for c in acc))
    img = Image.blend(img, Image.blend(img, glow.filter(ImageFilter.GaussianBlur(30)).resize((w, h)), 0.5), 0.55)''')
c.write_text(s, encoding="utf-8")
print("chart ok")
t = pathlib.Path("tg.py"); g = t.read_text(encoding="utf-8")
a = "        await asyncio.sleep(0.2)"
assert g.count(a) == 1
g = g.replace(a, "        await asyncio.sleep(0.1)", 1)
t.write_text(g, encoding="utf-8")
print("tg ok")
