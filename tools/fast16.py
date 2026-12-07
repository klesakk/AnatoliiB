import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
a = "from PIL import Image, ImageDraw, ImageFilter, ImageFont"
assert s.count(a) == 1
c.write_text(s.replace(a, "from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont", 1), encoding="utf-8")
print("import ok")
