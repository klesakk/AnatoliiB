p = "tg.py"
s = open(p).read()
old = '''def chart_caption(m) -> str:
    _d = Pos.ton_delta(m["spent"], m.get("gross") or m["worth"])
    _tag = ("🎯 снайп" if m.get("src") == "снайп"
            else "📡 копия" if m.get("src") else "")
    head = f"<b>{m['sym']}/TON</b>" + (f" · {_tag}" if _tag else "")
    return (head + "\\n"
            f"{em('diamond','💎')} <b>{'+' if _d >= 0 else '−'}{sol_str(abs(_d))} TON</b>"
            f" · <b>{m['pnl']:+.2f}%</b>\\n"
            f"<i>обновлено {time.strftime('%H:%M:%S', time.gmtime(time.time() + (m.get('tz') or 180) * 60))}</i>")'''
assert s.count(old) == 1
new = '''def chart_caption(m) -> str:
    _d = Pos.ton_delta(m["spent"], m.get("gross") or m["worth"])
    _tag = ("🎯 снайп" if m.get("src") == "снайп"
            else "📡 копия" if m.get("src") else "")
    head = f"<b>{m['sym']}/TON</b>" + (f" · {_tag}" if _tag else "")

    def _ex(v):
        try:
            return "{:,}".format(int(v)).replace(",", " ")
        except Exception:
            return "—"
    _en = float(m.get("entry_ton") or 0)
    if _en <= 0 and m.get("spent") and m.get("tok"):
        _en = float(m["spent"]) / float(m["tok"])
    cap = (head + "\\n"
           f"{em('diamond','💎')} <b>{'+' if _d >= 0 else '−'}{sol_str(abs(_d))} TON</b>"
           f" · <b>{m['pnl']:+.2f}%</b>\\n")
    cap += ("<i>MC</i> <b>%s</b>   <i>Ликв</i> <b>%s</b>\\n"
            % (("$" + _ex(m["ex"]["mcap"])) if m["ex"].get("mcap") else "—",
               ("$" + _ex(m["ex"]["liq"])) if m["ex"].get("liq") else "—"))
    cap += ("<i>Объём</i> <b>%s</b>   <i>Холдеры</i> <b>%s</b>\\n"
            % (("$" + _ex(m["ex"]["vol24"])) if m["ex"].get("vol24") else "—",
               _ex(m["holders"]) if m["holders"] else "—"))
    cap += ("<i>Вход</i> <b>%s</b>   <i>Цена</i> <b>%s</b>\\n"
            % (("%s TON" % CH._pxf(_en)) if _en > 0 else "—",
               "%s TON" % CH._pxf(float(m.get("px_ton") or 0))))
    if m.get("liq_ton"):
        cap += "<i>Ликвидность</i> <b>%.3f TON</b>\\n" % float(m["liq_ton"])
    if m.get("out25") or m.get("out50") or m.get("out100"):
        cap += "<i>Выход 25/50/100%%</i> <b>%.4f / %.4f / %.4f TON</b>\\n" % (
            float(m.get("out25") or 0), float(m.get("out50") or 0),
            float(m.get("out100") or 0))
    if m.get("tax"):
        cap += "<i>Налог на выход</i> <b>%g%%</b>\\n" % (float(m["tax"]) / 100)
    if m["hi24"] > m["lo24"]:
        _r = max(0.0, min(100.0, (m["px"] - m["lo24"]) / (m["hi24"] - m["lo24"]) * 100))
        cap += "<code>%s</code> %d%%\\n" % (
            _range_bar(m["lo24"], m["hi24"], m["entry"], m["px"]), int(_r))
    if m["dur"]:
        cap += "<i>Держу</i> <b>%s</b>\\n" % m["dur"]
    if m.get("tok"):
        cap += "<i>Позиция</i> <b>%.6f TON · %s шт</b>\\n" % (
            float(m["worth"]), _tokf(m["tok"]))
    cap += "<i>обновлено %s</i>" % time.strftime(
        "%H:%M:%S", time.gmtime(time.time() + (m.get("tz") or 180) * 60))
    return cap'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
