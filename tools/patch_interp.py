import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
i1 = s.index("def pos_chart(")
i2 = s.index("def pos_chart(", i1 + 1)
head, tail = s[:i2], s[i2:]
old = '''    vals = [float(c["c"]) for c in cs]'''
assert tail.count(old) == 1, "vals"
tail = tail.replace(old, '''    if 1 < len(cs) < 8:
        _n = 24
        _o = []
        for _k in range(_n):
            _t = _k / (_n - 1) * (len(cs) - 1)
            _a = int(_t)
            _b = min(_a + 1, len(cs) - 1)
            _v = float(cs[_a]["c"]) * (1 - (_t - _a)) + float(cs[_b]["c"]) * (_t - _a)
            _o.append({"o": _v, "h": _v, "l": _v, "c": _v})
        cs = _o
    vals = [float(c["c"]) for c in cs]''')
P.write_text(head + tail, encoding="utf-8")
print("patched interp")
