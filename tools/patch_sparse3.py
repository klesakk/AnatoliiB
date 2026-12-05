import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    hs = sorted(c["h"] for c in data)
    ls = sorted(c["l"] for c in data)'''
assert s.count(old) == 1, "hl"
s = s.replace(old, '''    if len(data) < 6:
        hs = sorted(c["c"] for c in data)
        ls = list(hs)
    else:
        hs = sorted(c["h"] for c in data)
        ls = sorted(c["l"] for c in data)''')

old = '''    if len(pts) > 1:
        d.line(pts, fill=accent_d, width=5, joint="curve")'''
assert s.count(old) == 1, "line"
s = s.replace(old, '''    if len(pts) > 1 and n < 6:
        d.polygon(pts + [(pts[-1][0], bot), (pts[0][0], bot)], fill=(24, 36, 30))
    if len(pts) > 1:
        d.line(pts, fill=accent_d, width=5, joint="curve")''')

P.write_text(s, encoding="utf-8")
print("patched sparse3")
