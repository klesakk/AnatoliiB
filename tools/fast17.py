import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r("from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont",
  "from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont")
r('_DK_C: dict = {}', '''_DK_C: dict = {}
_OVM_C: dict = {}


def _ovmask(w: int, h: int):
    key = (w, h)
    hit = _OVM_C.get(key)
    if hit is not None:
        return hit
    a = _shadow(w, h).getchannel("A")
    vg = _vgrad(w, h)
    inv = ImageChops.multiply(a.point(lambda v: 255 - v), vg.point(lambda v: 255 - v)).point(lambda v: 255 - v)
    _OVM_C[key] = inv
    return inv''')
r('    img = Image.alpha_composite(img.convert("RGBA"), _shadow(w, h)).convert("RGB")',
  '    img.paste(_dark(w, h), (0, 0), _ovmask(w, h))')
r('    img = Image.composite(_dark(w, h), img, _vgrad(w, h))\n', '')
c.write_text(s, encoding="utf-8")
print("ok")
