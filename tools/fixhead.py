P = "services/chart.py"
s = open(P, encoding="utf-8").read()

A = '''    d.text((26, 14), str(meta.get("sym") or "?"), font=_f(34, True), fill=white)
    d.text((26, 60), "%s \u00b7 USD" % (meta.get("net") or "TON"), font=_f(12), fill=dim)

    chg = str(meta.get("chg") or "")
    if chg:
        f = _f(23, True)
        tw = d.textlength(chg, font=f) + 28
        d.rounded_rectangle([w - 26 - tw, 18, w - 26, 60], 11,
                            fill=(18, 44, 30) if up else (52, 24, 26))
        d.text((w - 26 - tw / 2, 39), chg, font=f, anchor="mm", fill=green if up else red)

    cols = [("FDV", meta.get("fdv")), ("LIQ", meta.get("liq")), ("VOL", meta.get("vol")),
            ("TXNS", meta.get("txns")), ("1H", meta.get("h1")), ("6H", meta.get("h6"))]
    cw2 = (w - 52) / len(cols)
    for i3, (name, val) in enumerate(cols):
        bx = 26 + i3 * cw2
        if i3:
            d.line([(bx - 13, 76), (bx - 13, 102)], fill=(30, 38, 50))
        d.text((bx, 76), name, font=_f(9), fill=dim)
        d.text((bx, 87), str(val or "0"), font=_f(14, True), fill=white)

    d.line([(26, 110), (w - 26, 110)], fill=(26, 34, 45))

    tx = 26
    for key, label in LABELS.items():
        fnt = _f(14, key == tf)
        tw = d.textlength(label, font=fnt)
        d.text((tx, 124), label, font=fnt, fill=white if key == tf else dim)
        if key == tf:
            d.rounded_rectangle([tx, 145, tx + tw, 147], 1, fill=accent)
        tx += tw + 20

    left, right = 20, w - 84
    top, volh = 166, 62
    bot = h - 46 - volh'''

B = '''    sym = str(meta.get("sym") or "?")[:12]
    _ss = 50
    sf = _f(_ss, True)
    while d.textlength(sym, font=sf) > w * 0.5 and _ss > 26:
        _ss -= 2
        sf = _f(_ss, True)
    d.text((26, 6), sym, font=sf, fill=white)
    d.text((28, 12 + _ss), "%s \u00b7 USD" % (meta.get("net") or "TON"), font=_f(13), fill=dim)

    chg = str(meta.get("chg") or "")
    col = green if up else red
    if chg:
        f = _f(38, True)
        tw = d.textlength(chg, font=f)
        d.text((w - 30, 20), chg, font=f, anchor="ra", fill=col)
        ax = int(w - 30 - tw - 46)
        for k in range(3):
            yy = 24 + k * 13
            if up:
                d.line([ax, yy + 9, ax + 15, yy], fill=col, width=3)
                d.line([ax + 15, yy, ax + 30, yy + 9], fill=col, width=3)
            else:
                d.line([ax, yy, ax + 15, yy + 9], fill=col, width=3)
                d.line([ax + 15, yy + 9, ax + 30, yy], fill=col, width=3)

    cols = [("FDV", meta.get("fdv"), 1), ("LIQ", meta.get("liq"), 1),
            ("VOL", meta.get("vol"), 1), ("TXNS", meta.get("txns"), 0),
            ("1H", meta.get("h1"), 2), ("6H", meta.get("h6"), 2)]
    cw2 = (w - 52) / len(cols)
    for i3, (name, val, kind) in enumerate(cols):
        bx = 26 + i3 * cw2
        if i3:
            d.line([(bx - 14, 88), (bx - 14, 140)], fill=(30, 38, 50), width=2)
        d.text((bx, 88), name, font=_f(11), fill=dim)
        txt = str(val or "0")
        if kind == 1 and txt and not txt.startswith("$"):
            txt = "$" + txt
        vc = white if kind != 2 else (red if txt.startswith("-") else green)
        _vs = 24
        vf = _f(_vs, True)
        while d.textlength(txt, font=vf) > cw2 - 14 and _vs > 14:
            _vs -= 1
            vf = _f(_vs, True)
        d.text((bx, 105), txt, font=vf, fill=vc)

    d.line([(26, 148), (w - 26, 148)], fill=(26, 34, 45))

    tx = 26
    for key, label in LABELS.items():
        fnt = _f(16, key == tf)
        tw = d.textlength(label, font=fnt)
        d.text((tx, 160), label, font=fnt, fill=white if key == tf else dim)
        if key == tf:
            d.rounded_rectangle([tx, 183, tx + tw, 186], 2, fill=accent)
        tx += tw + 22

    left, right = 20, w - 84
    top, volh = 204, 58
    bot = h - 44 - volh'''

assert s.count(A) == 1, s.count(A)
s = s.replace(A, B)

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okhead")
