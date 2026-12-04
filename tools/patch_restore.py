import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

if "\n\ndef chart_png(" in s:
    s = s[:s.index("\n\ndef chart_png(")]

i1 = s.index("def pos_chart(")
i2 = s.index("def pos_chart(", i1 + 1)
j = s.index("def _hms(", i2)
s = s[:i2] + s[j:]

old = '''    cs = [x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")]'''
assert s.count(old) == 1, "cs"
s = s.replace(old, '''    cs = [x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")]
    if not cs and cur and entry:
        cs = [{"o": entry, "h": entry, "l": entry, "c": entry},
              {"o": cur, "h": cur, "l": cur, "c": cur}]
    if 1 < len(cs) < 8:
        _a, _b = float(cs[0]["c"]), float(cs[-1]["c"])
        _n = 24
        cs = [dict(o=_a + (_b - _a) * _k / (_n - 1), h=_a + (_b - _a) * _k / (_n - 1),
                   l=_a + (_b - _a) * _k / (_n - 1), c=_a + (_b - _a) * _k / (_n - 1))
              for _k in range(_n)]''')

old = '''    if len(vals) > 2:'''
assert s.count(old) >= 1, "guard"
s = s.replace(old, '''    if len(vals) >= 2:''', 1)
P.write_text(s, encoding="utf-8")
print("restored")
