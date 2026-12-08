import io

I = "services/i18n.py"
s = io.open(I, encoding="utf-8").read()
a = "_EXTRA = {\n"
assert s.count(a) == 1
add = ""
for w, en, zh, es, tr in (("торгуется", "is traded", "交易", "se cotiza", "işlem görüyor"),
                          ("внешнем", "external", "外部", "externo", "harici")):
    if '"%s": {' % w in s:
        continue
    add += '    "%s": {"en": "%s", "zh": "%s", "es": "%s", "tr": "%s"},\n' % (w, en, zh, es, tr)
assert add
s = s.replace(a, a + add)
io.open(I, "w", encoding="utf-8").write(s)
print("ok")
