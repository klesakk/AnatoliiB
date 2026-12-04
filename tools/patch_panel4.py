import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''    _a = []
    if inf.get("tax"):
        _a.append(("налог %d%%" % int(inf["tax"] / 100), (231, 76, 60)))
    else:
        _a.append(("налог 0%", (46, 204, 113)))
    if inf.get("liq_ton"):
        _a.append(("ликв %.3f TON" % float(inf["liq_ton"]), _wt))'''
assert s.count(old) == 1, "a"
new = '''    _a = []
    if inf.get("liq_ton"):
        if inf.get("tax"):
            _a.append(("налог %d%%" % int(inf["tax"] / 100), (231, 76, 60)))
        else:
            _a.append(("налог 0%", (46, 204, 113)))
        _a.append(("ликв %.3f TON" % float(inf["liq_ton"]), _wt))
    else:
        _a.append(("вне кривой", _gr))'''
s = s.replace(old, new)
P.write_text(s, encoding="utf-8")
print("ok")
