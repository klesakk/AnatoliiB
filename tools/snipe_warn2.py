import io

I = "services/i18n.py"
s = io.open(I, encoding="utf-8").read()
assert '"используйте": {' not in s, "already present"
a = "_EXTRA = {\n"
assert s.count(a) == 1, "anchor: %d" % s.count(a)
s = s.replace(a, a + '    "используйте": {"en": "use", "zh": "使用", "es": "use", "tr": "kullanın"},\n')
io.open(I, "w", encoding="utf-8").write(s)
print("ok")
