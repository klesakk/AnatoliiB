import io
p = "services/i18n.py"
s = io.open(p, encoding="utf-8").read()
a = "_EXTRA = {\n"
assert s.count(a) == 1
add = ""
if '"коротким":' not in s:
    add += '    "коротким": {"en": "short", "zh": "短", "es": "corto", "tr": "kısa"},\n'
if '"кэшем":' not in s:
    add += '    "кэшем": {"en": "cache", "zh": "缓存", "es": "caché", "tr": "önbellek"},\n'
if add:
    s = s.replace(a, a + add, 1)
    io.open(p, "w", encoding="utf-8").write(s)
print("ok")
