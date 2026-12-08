import io
p = "services/i18n.py"
s = io.open(p, encoding="utf-8").read()
a = "_EXTRA = {\n"
assert s.count(a) == 1, ("a", s.count(a))
add = ('    "покупку": {"en": "purchase", "zh": "购买", "es": "compra", "tr": "alım"},\n'
       '    "круг": {"en": "round trip", "zh": "往返", "es": "ida y vuelta", "tr": "gidiş dönüş"},\n'
       '    "последняя": {"en": "last", "zh": "最后", "es": "última", "tr": "son"},\n'
       '    "реальная": {"en": "real", "zh": "真实", "es": "real", "tr": "gerçek"},\n'
       '    "налога": {"en": "of tax", "zh": "税", "es": "de impuesto", "tr": "vergi"},\n'
       '    "газ": {"en": "gas", "zh": "燃气", "es": "gas", "tr": "gaz"},\n')
for w in ("покупку", "круг", "последняя", "реальная", "налога", "газ"):
    if '"%s":' % w in s:
        add = "\n".join(l for l in add.split("\n") if ('"%s":' % w) not in l)
s = s.replace(a, a + add, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
