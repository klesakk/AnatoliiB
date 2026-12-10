p = "services/chart.py"
s = open(p).read()
old = '''    if inf.get("mcap"):
        _a.append(("MC $" + _kf(inf["mcap"]), _wt))
    if inf.get("vol24"):
        _a.append(("объём $" + _kf(inf["vol24"]), _wt))'''
assert s.count(old) == 1
new = '''    def _ex(v):
        try:
            return "{:,}".format(int(v)).replace(",", " ")
        except Exception:
            return "—"
    if inf.get("mcap"):
        _a.append(("MC $" + _ex(inf["mcap"]), _wt))
    if inf.get("liq"):
        _a.append(("ликв $" + _ex(inf["liq"]), _wt))
    if inf.get("vol24"):
        _a.append(("объём $" + _ex(inf["vol24"]), _wt))'''
s = s.replace(old, new)
open(p, "w").write(s)

p = "tg.py"
s = open(p).read()
old = '''    rows = []
    if m["ex"].get("mcap"):
        rows.append(("MC", "$" + _kfmt(m["ex"]["mcap"])))
    if m["ex"].get("liq"):
        rows.append(("Ликв", "$" + _kfmt(m["ex"]["liq"])))
    if m["ex"].get("vol24"):
        rows.append(("Объём", "$" + _kfmt(m["ex"]["vol24"])))
    rows.append(("Холдеры", "{:,}".format(m["holders"]).replace(",", " ") if m["holders"] else "—"))
    if m["dur"]:
        rows.append(("Держу", m["dur"]))'''
assert s.count(old) == 1
new = '''    rows = []

    def _ex(v):
        try:
            return "{:,}".format(int(v)).replace(",", " ")
        except Exception:
            return "—"
    rows.append(("MC", ("$" + _ex(m["ex"]["mcap"])) if m["ex"].get("mcap") else "—"))
    rows.append(("Ликв", ("$" + _ex(m["ex"]["liq"])) if m["ex"].get("liq") else "—"))
    rows.append(("Объём", ("$" + _ex(m["ex"]["vol24"])) if m["ex"].get("vol24") else "—"))
    rows.append(("Холдеры", _ex(m["holders"]) if m["holders"] else "—"))
    _en = float(m.get("entry_ton") or 0)
    if _en <= 0 and m.get("spent") and m.get("tok"):
        _en = float(m["spent"]) / float(m["tok"])
    rows.append(("Вход", ("%s TON" % CH._pxf(_en)) if _en > 0 else "—"))
    rows.append(("Цена", "%s TON" % CH._pxf(float(m.get("px_ton") or 0))))
    if m["dur"]:
        rows.append(("Держу", m["dur"]))'''
s = s.replace(old, new)

old = '''            _en0 = float(m["entry_ton"] or 0)
            if _en0 <= 0 and m.get("entry") and m.get("usd"):
                _en0 = float(m["entry"]) / float(m["usd"])'''
assert s.count(old) == 1
new = '''            _en0 = float(m["entry_ton"] or 0)
            if _en0 <= 0 and m.get("entry") and m.get("usd"):
                _en0 = float(m["entry"]) / float(m["usd"])
            if _en0 <= 0 and m.get("tok") and m.get("spent"):
                _en0 = float(m["spent"]) / float(m["tok"])'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
