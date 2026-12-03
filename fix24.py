p = "services/i18n.py"
s = open(p, encoding="utf-8").read()
old = '        plain = re.sub(r"<[^>]+>", "", line).strip()'
new = '        plain = re.sub(r"^[^\\w]+", "", re.sub(r"<[^>]+>", "", line)).strip()'
assert old in s, "нет якоря"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
