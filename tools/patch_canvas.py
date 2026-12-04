import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''              spent: float = 0.0, worth: float = 0.0, w: int = 1000, h: int = 760,'''
assert s.count(old) == 1, "sig"
s = s.replace(old, '''              spent: float = 0.0, worth: float = 0.0, w: int = 1000, h: int = 1180,''')
old = '''        x0, x1, y0, y1 = 44, 792, 152, 612'''
assert s.count(old) == 1, "geo"
s = s.replace(old, '''        x0, x1, y0, y1 = 44, 900, 152, 860''')
P.write_text(s, encoding="utf-8")
print("ok")
