import pathlib

T = pathlib.Path("tg.py")
s = T.read_text(encoding="utf-8")
old = '''           "out25": worth * 0.25, "out50": worth * 0.5,'''
assert s.count(old) == 1, "out100"
s = s.replace(old, '''           "out25": worth * 0.25, "out50": worth * 0.5, "out100": worth,''')
T.write_text(s, encoding="utf-8")

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''    row1 = []
    if inf.get("mcap"):
        row1.append("MC $" + _kf(inf["mcap"]))
    if inf.get("liq"):
        row1.append("Ликв $" + _kf(inf["liq"]))
    if inf.get("vol24"):
        row1.append("Объём $" + _kf(inf["vol24"]))
    if row1:
        d.text((56, 918), "  ·  ".join(row1), font=_f(21), fill=(160, 172, 186))
    row2 = []
    if inf.get("holders"):
        row2.append("{:,}".format(int(inf["holders"])).replace(",", " ") + " холдеров")
    if inf.get("dur"):
        row2.append("держу " + inf["dur"])
    if row2:
        d.text((56, 954), "  ·  ".join(row2), font=_f(21), fill=(160, 172, 186))'''
assert s.count(old) == 1, "panel"
new = '''    _gr = (110, 122, 138)
    _wt = (198, 208, 220)

    def _row(y, items):
        x = 56
        for _i, (_t, _c) in enumerate(items):
            d.text((x, y), _t, font=_f(19), fill=_c)
            x += d.textlength(_t, font=_f(19))
            if _i < len(items) - 1:
                d.text((x + 7, y), "·", font=_f(19), fill=_gr)
                x += 21

    _a = []
    if inf.get("tax"):
        _a.append(("налог %d%%" % int(inf["tax"] / 100), (231, 76, 60)))
    else:
        _a.append(("налог 0%", (46, 204, 113)))
    if inf.get("liq_ton"):
        _a.append(("ликв %.3f TON" % float(inf["liq_ton"]), _wt))
    if inf.get("mcap"):
        _a.append(("MC $" + _kf(inf["mcap"]), _wt))
    if inf.get("vol24"):
        _a.append(("объём $" + _kf(inf["vol24"]), _wt))
    _row(918, _a)

    _b = []
    for _lbl, _key in (("25%", "out25"), ("50%", "out50"), ("100%", "out100")):
        if inf.get(_key):
            _b.append(("выход " + _lbl + " → %.4f TON" % float(inf[_key]), _wt))
    if inf.get("holders"):
        _b.append(("{:,}".format(int(inf["holders"])).replace(",", " ") + " холд.", _gr))
    if inf.get("dur"):
        _b.append(("держу " + inf["dur"], _gr))
    if _b:
        _row(954, _b)'''
s = s.replace(old, new)
P.write_text(s, encoding="utf-8")
print("ok")
