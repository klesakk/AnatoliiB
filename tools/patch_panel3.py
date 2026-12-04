import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''    _b = []
    for _lbl, _key in (("25%", "out25"), ("50%", "out50"), ("100%", "out100")):
        if inf.get(_key):
            _b.append(("выход " + _lbl + " → %.4f TON" % float(inf[_key]), _wt))'''
assert s.count(old) == 1, "b"
new = '''    _b = []
    if inf.get("out25") or inf.get("out50") or inf.get("out100"):
        _b.append(("выход 25/50/100%%: %.4f / %.4f / %.4f TON" % (
            float(inf.get("out25") or 0), float(inf.get("out50") or 0),
            float(inf.get("out100") or 0)), _wt))'''
s = s.replace(old, new)
P.write_text(s, encoding="utf-8")
print("ok")
