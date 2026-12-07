import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:45], s.count(a))
    s = s.replace(a, b, n)
r('''def _model_cov(path: str, w: int, h: int):''', '''_MF_C: dict = {}


def _model_final(path: str):
    hit = _MF_C.get(path)
    if hit is not None:
        return hit
    mi = _cover(Image.open(path).convert("RGB"), 470, 1010)
    mi = ImageEnhance.Brightness(mi).enhance(1.46)
    mi = ImageEnhance.Contrast(mi).enhance(1.07)
    mi = ImageEnhance.Color(mi).enhance(1.34)
    out = (mi, _mask(470, 1010))
    if len(_MF_C) > 12:
        _MF_C.clear()
    _MF_C[path] = out
    return out


def _model_cov(path: str, w: int, h: int):''')
r('''            mw, mh = 470, 1010
            mi = _model_cov(mp, mw, mh)
            mi = ImageEnhance.Brightness(mi).enhance(1.46)
            mi = ImageEnhance.Contrast(mi).enhance(1.07)
            mi = ImageEnhance.Color(mi).enhance(1.34)
            img.paste(mi, (w - mw, 148), _mask(mw, mh))''',
  '''            _mi, _msk = _model_final(mp)
            img.paste(_mi, (w - 470, 148), _msk)''')
r('img.save(path, "JPEG", quality=86, optimize=True)', 'img.save(path, "JPEG", quality=84)', s.count('img.save(path, "JPEG", quality=86, optimize=True)'))
c.write_text(s, encoding="utf-8")
print("ok")
