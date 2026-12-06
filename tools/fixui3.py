import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:40], s.count(a))
    s = s.replace(a, b, 1)
r('''f"{em('bolt','⚡️')} <i>кривая берёт 0.1 TON на вход · налог 10% на выход · ниже 0.5 TON — минус\\nналог берёт контракт токена, а не бот · на снайпах мы не берём</i>\\n{DIV}\\nстатус:''', '''{DIV}\\n{em('bolt','⚡️')} <b>Комиссии кривой — не наши</b>\\n<i>Контракт токена забирает фиксированные 0.1 TON с каждой покупки и 10% с продажи. На снайпах наш 1% выключен, мы не берём ничего.</i>\\n<i>По деньгам: при входе 0.5 TON сразу уходит 0.1 — чтобы выйти в ноль, нужен рост около 39%. На 1 TON около 23%, на 2 TON около 17%. На мелких входах порог доходит до 110% и выше.</i>\\n{DIV}\\nстатус:''')
r('''        rows.append([Btn("0%", "snipe:tax:0", "coin"),
                     Btn("3%", "snipe:tax:300", "coin"),
                     Btn("5%", "snipe:tax:500", "coin"),
                     Btn("любой", "snipe:tax:-1", "coin")])
''', '')
r('''            f"налог на выход: <b>{'≤ ' + str(c['max_tax'] // 100) + '%' if c['max_tax'] > 0 else 'любой'}</b>\\n"
''', '')
p.write_text(s, encoding="utf-8")
print("tg ok")
e = pathlib.Path("services/engines.py"); t = e.read_text(encoding="utf-8")
t = t.replace('int(u.get("max_tax", 500))', 'int(u.get("max_tax", 0))', 1)
t = t.replace('int(_u0.get("max_tax") or 500)', 'int(_u0.get("max_tax") or 0)', 1)
e.write_text(t, encoding="utf-8")
print("eng ok")
i = pathlib.Path("services/i18n.py"); q = i.read_text(encoding="utf-8")
if '"входах"' not in q:
    q = q.rstrip("\n") + '\n\n_EXTRA.update({"комиссии": {"en": "fees"}, "наши": {"en": "our"}, "контракт": {"en": "contract"}, "забирает": {"en": "takes"}, "фиксированные": {"en": "fixed"}, "каждой": {"en": "each"}, "покупки": {"en": "buy"}, "продажи": {"en": "sell"}, "снайпах": {"en": "snipes"}, "наш": {"en": "our"}, "выключен": {"en": "off"}, "берём": {"en": "take"}, "ничего": {"en": "nothing"}, "что": {"en": "that"}, "это": {"en": "this"}, "значит": {"en": "means"}, "деньгам": {"en": "money"}, "входе": {"en": "entry"}, "сразу": {"en": "immediately"}, "уходит": {"en": "goes"}, "чтобы": {"en": "to"}, "выйти": {"en": "exit"}, "ноль": {"en": "zero"}, "нужен": {"en": "need"}, "рост": {"en": "growth"}, "около": {"en": "about"}, "мелких": {"en": "small"}, "входах": {"en": "entries"}, "порог": {"en": "threshold"}, "доходит": {"en": "reaches"}, "выше": {"en": "higher"}, "при": {"en": "at"}, "по": {"en": "by"}, "на": {"en": "on"}, "мы": {"en": "we"}, "не": {"en": "not"}})\n'
    i.write_text(q, encoding="utf-8")
print("i18n ok")
