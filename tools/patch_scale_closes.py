import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    if len(data) < 6:
        hs = sorted(c["c"] for c in data)
        ls = list(hs)
    else:
        hs = sorted(c["h"] for c in data)
        ls = sorted(c["l"] for c in data)'''
assert s.count(old) == 1, "hl"
s = s.replace(old, '''    hs = sorted(c["c"] for c in data)
    ls = list(hs)''')

old = '''    if hi <= lo:
        pad0 = (abs(hi) or 1.0) * 0.015
        hi += pad0
        lo -= pad0
    span = (hi - lo) or (abs(hi) or 1.0)'''
assert s.count(old) == 1, "span"
s = s.replace(old, '''    if hi <= lo:
        pad0 = (abs(hi) or 1.0) * 0.015
        hi += pad0
        lo -= pad0
    else:
        pad1 = (hi - lo) * 0.08
        hi += pad1
        lo -= pad1
    span = (hi - lo) or (abs(hi) or 1.0)''')

old = '''    if len(pts) > 1 and n < 12:'''
assert s.count(old) == 1, "poly"
s = s.replace(old, '''    if len(pts) > 1 and n < 40:''')

P.write_text(s, encoding="utf-8")
print("patched scale closes")
