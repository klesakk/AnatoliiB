import re, pathlib
p = pathlib.Path("services/i18n.py"); s = p.read_text(encoding="utf-8")
pat = re.compile(r"^[ \t]*def _one\(m\):[\s\S]*?_EXTRA_PAT\.sub\(_one, text\)[ \t]*$", re.M)
n = len(pat.findall(s))
assert n == 1, n
s = pat.sub("    text = _EXTRA_PAT.sub(lambda m: (_EXTRA.get(m.group(0).lower()) or {}).get(lang) or m.group(0), text)", s)
p.write_text(s, encoding="utf-8")
print("localize restored")
