import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:50], s.count(a))
    s = s.replace(a, b, 1)
r('TFS = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15),',
  'POS_CHART = False\nTFS = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15),')
r('''    glow = Image.new("RGB", (w, h), (7, 10, 15))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-w * 0.15, h * 0.05, w * 1.15, h * 1.25], fill=(17, 44, 52))
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img = Image.blend(img, glow, 0.5)''',
  '''    _qw, _qh = max(1, w // 4), max(1, h // 4)
    glow = Image.new("RGB", (_qw, _qh), (7, 10, 15))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-_qw * 0.15, _qh * 0.05, _qw * 1.15, _qh * 1.25], fill=(17, 44, 52))
    glow = glow.filter(ImageFilter.GaussianBlur(38)).resize((w, h))
    img = Image.blend(img, glow, 0.5)''')
r('''    gl = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(gl).ellipse([60, 300, 620, 560], fill=tuple(int(c * 0.40) for c in acc))
    gl = gl.filter(ImageFilter.GaussianBlur(95))''',
  '''    _qw, _qh = max(1, w // 4), max(1, h // 4)
    gl = Image.new("RGB", (_qw, _qh), (0, 0, 0))
    ImageDraw.Draw(gl).ellipse([_qw * 0.06, _qh * 0.254, _qw * 0.62, _qh * 0.475],
                               fill=tuple(int(c * 0.40) for c in acc))
    gl = gl.filter(ImageFilter.GaussianBlur(24)).resize((w, h))''')
r('''        if n >= 40:
            d.line(pts, fill=accent_d, width=4, joint="curve")
            d.line(pts, fill=accent, width=2, joint="curve")''',
  '''        if n >= 40:
            _ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            _od = ImageDraw.Draw(_ov)
            _od.polygon(pts + [(pts[-1][0], bot), (pts[0][0], bot)], fill=accent + (46,))
            _od.line(pts, fill=accent + (66,), width=10, joint="curve")
            img = Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB")
            d = ImageDraw.Draw(img)
            d.line(pts, fill=accent_d, width=4, joint="curve")
            d.line(pts, fill=accent, width=2, joint="curve")''')
r('    if isinstance(chart, (list, tuple)) and len(chart) > 0:',
  '''    _inf = info or {}
    _rows = []
    if _inf.get("mcap"):
        _rows.append(("MC", "$" + _kf2(_inf["mcap"])))
    if _inf.get("liq"):
        _rows.append(("Ликв", "$" + _kf2(_inf["liq"])))
    _rows = _rows[:2]
    if _rows:
        for _j, (_k1, _v1) in enumerate(_rows):
            _xx = 56 + _j * 300
            d.text((_xx, 700), _k1, font=_f(16), fill=soft)
            d.text((_xx, 724), _v1, font=_f(26, True), fill=white)
    _lo = float(_inf.get("lo24") or 0)
    _hi = float(_inf.get("hi24") or 0)
    _bar = str(_inf.get("bar") or "")
    if _hi > _lo > 0 and _bar:
        d.text((56, 810), "диапазон 24ч", font=_f(16), fill=soft)
        d.text((56, 834), _bar, font=_f(40, True), fill=white)
        d.text((56 + d.textlength(_bar, font=_f(40, True)) + 14, 840),
               "%d%%" % int(_inf.get("rng") or 0), font=_f(20, True), fill=soft)
    if POS_CHART and isinstance(chart, (list, tuple)) and len(chart) > 0:''')
c.write_text(s, encoding="utf-8")
print("chart ok")
t = pathlib.Path("tg.py"); g = t.read_text(encoding="utf-8")
a1 = '        await render(bot, chat_id, uid, (note + "\\n\\n" if note else "") + text, kb_main(False, chain, 0.0), photo=True)'
assert g.count(a1) == 1
g = g.replace(a1, a1.replace(", photo=True)", ")"))
a2 = '    await render(bot, chat_id, uid, "\\n".join(head), kb_main(True, chain, total), photo=True)'
assert g.count(a2) == 1
g = g.replace(a2, a2.replace(", photo=True)", ")"))
a3 = '    if not path and len(m["ohlc"] or []) >= 2:'
assert g.count(a3) == 1
g = g.replace(a3, '    if not path:')
t.write_text(g, encoding="utf-8")
print("tg ok")
i = pathlib.Path("services/i18n.py"); q = i.read_text(encoding="utf-8")
if '"диапазон"' not in q:
    q = q.rstrip("\n") + '\n\n_EXTRA.update({"диапазон": {"en": "range"}})\n'
    i.write_text(q, encoding="utf-8")
print("i18n ok")
