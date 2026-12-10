p = "services/i18n.py"
s = open(p).read()
anchor = '"ton не пришёл от продажи dedust": {"en": "TON did not arrive from the dedust sale", "zh": "DeDust 卖出未收到 TON", "es": "el TON no llegó de la venta en dedust", "tr": "dedust satışından TON gelmedi"},'
assert s.count(anchor) == 1
add = (anchor + "\n"
       + '"читаются": {"en": "are read", "zh": "可读取", "es": "se leen", "tr": "okunuyor"},\n'
       + '"dedust: резервы не читаются (%s / %s)": {"en": "dedust: reserves not read (%s / %s)", "zh": "dedust：储备读取失败（%s / %s）", "es": "dedust: reservas no leídas (%s / %s)", "tr": "dedust: rezervler okunamadı (%s / %s)"},')
s = s.replace(anchor, add)
open(p, "w").write(s)
print("patched")
