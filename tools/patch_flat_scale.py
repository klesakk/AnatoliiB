import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    if hi <= lo:
        hi, lo = max(hs[-1], lo), min(ls[0], hi)
    span = (hi - lo) or (hi or 1.0)'''
assert s.count(old) == 1, "span"
s = s.replace(old, '''    if hi <= lo:
        hi, lo = max(hs[-1], lo), min(ls[0], hi)
    if hi <= lo:
        pad0 = (abs(hi) or 1.0) * 0.015
        hi += pad0
        lo -= pad0
    span = (hi - lo) or (abs(hi) or 1.0)''')

P.write_text(s, encoding="utf-8")
print("patched flat scale")
