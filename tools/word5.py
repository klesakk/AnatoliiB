import io
p = "services/i18n.py"
s = io.open(p, encoding="utf-8").read()
if '"реальный":' not in s:
    a = "_EXTRA = {\n"
    assert s.count(a) == 1
    s = s.replace(a, a + '    "реальный": {"en": "real", "zh": "真实", "es": "real", "tr": "gerçek"},\n', 1)
    io.open(p, "w", encoding="utf-8").write(s)
print("ok")
