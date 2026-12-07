import pathlib
i = pathlib.Path("services/i18n.py"); q = i.read_text(encoding="utf-8")
a = '    if not isinstance(text, str):\n        text = "" if text is None else str(text)'
print("count:", q.count(a))
k = q.index("def localize(")
j = q.index(a, k)
q = q[:j] + a + '\n    if lang == "ru" and not re.search("[A-Za-z]", text):\n        return text' + q[j + len(a):]
i.write_text(q, encoding="utf-8")
print("ok")
