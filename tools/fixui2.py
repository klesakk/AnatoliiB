import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:40], s.count(a))
    s = s.replace(a, b, 1)
r('— минус</i>\\n{DIV}\\nстатус:', '— минус\\nналог берёт контракт токена, а не бот · на снайпах мы не берём</i>\\n{DIV}\\nстатус:')
r("{'≤ ' + str(c['max_tax'] // 100) if c['max_tax'] > 0 else '∞'}%", "{'≤ ' + str(c['max_tax'] // 100) + '%' if c['max_tax'] > 0 else 'любой'}")
r('Btn("налог 0%", "snipe:tax:0", "coin")', 'Btn("0%", "snipe:tax:0", "coin")')
r('Btn("∞", "snipe:tax:-1", "coin")', 'Btn("любой", "snipe:tax:-1", "coin")')
r('await cb.answer("∞" if v < 0 else', 'await cb.answer("любой" if v < 0 else')
p.write_text(s, encoding="utf-8")
print("ui ok")
i = pathlib.Path("services/i18n.py"); t = i.read_text(encoding="utf-8")
if '"снайпах"' not in t:
    t = t.rstrip("\n") + '\n\n_EXTRA.update({"токена": {"en": "token"}, "снайпах": {"en": "snipes"}, "мы": {"en": "we"}, "берём": {"en": "take"}, "любой": {"en": "any"}})\n'
    i.write_text(t, encoding="utf-8")
print("i18n ok")
