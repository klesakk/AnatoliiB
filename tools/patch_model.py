import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
i1 = s.index("def pos_chart(")
i2 = s.index("def pos_chart(", i1 + 1)
head, tail = s[:i2], s[i2:]

old = '''    import os
    from PIL import ImageDraw, ImageFilter'''
assert tail.count(old) == 1, "import"
tail = tail.replace(old, '''    import os
    from PIL import ImageDraw, ImageEnhance, ImageFilter''')

old = '''    img = Image.new("RGB", (w, h), "#080b10")
    glow = Image.new("RGB", (w, h), (0, 0, 0))'''
assert tail.count(old) == 1, "bg"
tail = tail.replace(old, '''    img = Image.new("RGB", (w, h), "#080b10")
    try:
        _mp = _model()
        if _mp:
            _mi = _cover(Image.open(_mp).convert("RGB"), w, h)
            _mi = ImageEnhance.Brightness(_mi).enhance(0.28)
            _mi = ImageEnhance.Color(_mi).enhance(1.35)
            img = Image.blend(img, _mi, 0.88)
            img = Image.blend(img, Image.new("RGB", (w, h), (5, 8, 13)), 0.42)
    except Exception:
        pass
    glow = Image.new("RGB", (w, h), (0, 0, 0))''')
P.write_text(head + tail, encoding="utf-8")
print("patched model")
