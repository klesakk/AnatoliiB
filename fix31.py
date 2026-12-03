p = "tg.py"
s = open(p, encoding="utf-8").read()
old = '    "star": "5172716095697584957",'
new = '    "star": "5172716095697584957",\n    "globe": "5332618260703624145",'
assert old in s, "нет якоря star"
s = s.replace(old, new, 1)
s = s.replace('Btn("Язык", "m:lang", "help", "primary")', 'Btn("Язык", "m:lang", "globe", "primary")', 1)
s = s.replace('Btn("Гайд", "m:guide", "help", "primary")', 'Btn("Гайд", "m:guide", "hist", "primary")', 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
