import pathlib

P = pathlib.Path("services/positions.py")
s = P.read_text(encoding="utf-8")
old = '''def pnl_pct(rpc, row):'''
assert s.count(old) == 1, "anchor"
s = s.replace(old, '''def curve_info(mint: str):
    """(налог на продажу в bps, ликвидность в TON) — для торговой панели."""
    try:
        if not TT.is_curve(mint):
            return 0, 0.0
        d = TT.bonding_data(mint)
        return int(d[5]) * 10, int(d[2]) / 1e9
    except Exception:
        return 0, 0.0


def pnl_pct(rpc, row):''')
P.write_text(s, encoding="utf-8")

T = pathlib.Path("tg.py")
s = T.read_text(encoding="utf-8")
old = '''           "entry_ton": (spent / tok) if tok else 0.0,'''
assert s.count(old) == 1, "out"
s = s.replace(old, '''           "entry_ton": (spent / tok) if tok else 0.0,
           "tax": _tax, "liq_ton": _liq_ton,
           "out25": worth * 0.25, "out50": worth * 0.5,''')
old = '''    try:
        _pt0 = float(await asyncio.to_thread(Pos.current_price_ton, pos))
    except Exception:
        _pt0 = 0.0'''
assert s.count(old) == 1, "tax calc"
s = s.replace(old, '''    try:
        _pt0 = float(await asyncio.to_thread(Pos.current_price_ton, pos))
    except Exception:
        _pt0 = 0.0
    try:
        _tax, _liq_ton = await asyncio.to_thread(Pos.curve_info, mint)
    except Exception:
        _tax, _liq_ton = 0, 0.0''')
T.write_text(s, encoding="utf-8")

C = pathlib.Path("services/chart.py")
s = C.read_text(encoding="utf-8")
old = '''    row = []
    if inf.get("lo24") and inf.get("hi24"):
        row.append("24ч %.8f – %.8f" % (inf["lo24"], inf["hi24"]))
    if inf.get("vol24"):
        row.append("Объём $" + _kf2(inf["vol24"]))
    if inf.get("liq"):
        row.append("Ликв $" + _kf2(inf["liq"]))
    if inf.get("mcap"):
        row.append("MC $" + _kf2(inf["mcap"]))
    if inf.get("holders"):
        row.append("%d холдеров" % int(inf["holders"]))'''
assert s.count(old) == 1, "row"
s = s.replace(old, '''    row = []
    if inf.get("lo24") and inf.get("hi24"):
        row.append("24ч %.8f – %.8f" % (inf["lo24"], inf["hi24"]))
    if inf.get("liq_ton"):
        row.append("Ликв %.3f TON" % float(inf["liq_ton"]))
    if inf.get("holders"):
        row.append("%d холдеров" % int(inf["holders"]))
    if inf.get("vol24"):
        row.append("Объём 24ч $" + _kf2(inf["vol24"]))''')
old = '''    d.text((40, 688), "от входа %+.1f%%" % float(inf.get("dist") or 0.0), font=_f(24, True), fill=acc)
    d.text((40, 724), "t.me/pumprdr_bot", font=_f(16), fill=(104, 116, 132))
    d.text((w - 40, 724), "PumpRadar · " + _hms(tz), font=_f(16, True), fill=acc, anchor="ra")'''
assert s.count(old) == 1, "panel"
s = s.replace(old, '''    if inf.get("out25") or inf.get("out50") or worth:
        d.text((40, 682), "выход 25%% ≈ %.6f · 50%% ≈ %.6f · 100%% ≈ %.6f TON"
               % (float(inf.get("out25") or 0), float(inf.get("out50") or 0), worth),
               font=_f(19, True), fill=(226, 234, 246))
    _tax = int(inf.get("tax") or 0)
    d.text((40, 708), "налог на продажу %.1f%% · слип %s · от входа %+.1f%%"
           % (_tax / 100.0, "2%", float(inf.get("dist") or 0.0)),
           font=_f(15), fill=acc)
    d.text((40, 736), "t.me/pumprdr_bot", font=_f(13), fill=(104, 116, 132))
    d.text((w - 40, 736), "PumpRadar · " + _hms(tz), font=_f(13, True), fill=acc, anchor="ra")''')
C.write_text(s, encoding="utf-8")
print("panel ok")
