import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    if av >= 1:
        return f"{sign}{av:.3g}"
    if av >= 0.001:
        return (f"{sign}{av:.6f}").rstrip("0").rstrip(".")
    frac = f"{av:.18f}".split(".")[1]
    zeros = len(frac) - len(frac.lstrip("0"))
    sig = frac.lstrip("0")[:4].rstrip("0") or "0"
    return f"{sign}0.0{str(zeros).translate(_SUB)}{sig}"'''
assert s.count(old) == 1, "pxf body"
s = s.replace(old, '''    if av >= 1:
        return f"{sign}{av:.3g}"
    if av >= 0.0001:
        return (f"{sign}{av:.8f}").rstrip("0").rstrip(".")
    return (f"{sign}{av:.10f}").rstrip("0").rstrip(".")''')

P.write_text(s, encoding="utf-8")
print("patched pxf")
