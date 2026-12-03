p = "tg.py"
s = open(p, encoding="utf-8").read()
old = 'def Btn(text, data=None, icon=None, style=None, url=None):\n    text = i18n.word(CUR["v"], text)'
new = 'def Btn(text, data=None, icon=None, style=None, url=None):\n    text = i18n.localize(CUR["v"], text)'
assert old in s, "нет якоря"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
