import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
a = "        if len(vals) > 2:"
assert s.count(a) == 1
s = s.replace(a, '''        if _b > 0 and vals:
            vals[-1] = _b
''' + a, 1)
c.write_text(s, encoding="utf-8")
print("truth2 ok")
