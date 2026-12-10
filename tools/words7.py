import io, re
p = "services/i18n.py"
s = io.open(p, encoding="utf-8").read()
m = re.search(r"_EXTRA\s*=\s*\{", s)
assert m, "no _EXTRA"
i = m.end()
add = ""
for k, en, zh, es, tr in [
    ("налогом", "with an exit tax", "有出场税", "con impuesto de salida", "cikis vergili"),
    ("отсекаются", "are filtered out", "被过滤掉", "se descartan", "filtrelenir"),
    ("контракты", "contracts", "合约", "contratos", "kontratlar"),
    ("побора", "levy", "抽成", "tasa", "kesinti"),
]:
    if '"%s":' % k in s:
        continue
    add += '    "%s": {"en": "%s", "zh": "%s", "es": "%s", "tr": "%s"},\n' % (k, en, zh, es, tr)
assert add, "nothing to add"
s = s[:i] + "\n" + add + s[i:]
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
