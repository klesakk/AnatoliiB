import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    kk = int(len(data) * 0.03)'''
assert s.count(old) == 1, "kk"
s = s.replace(old, '''    kk = max(1, int(len(data) * 0.03)) if len(data) >= 4 else 0''')

old = '''    if len(pts) > 1 and n < 6:
        d.polygon(pts + [(pts[-1][0], bot), (pts[0][0], bot)], fill=(24, 36, 30))'''
assert s.count(old) == 1, "poly"
s = s.replace(old, '''    if len(pts) > 1 and n < 12:
        d.polygon(pts + [(pts[-1][0], bot), (pts[0][0], bot)], fill=(24, 36, 30))''')

P.write_text(s, encoding="utf-8")
print("patched trim")
