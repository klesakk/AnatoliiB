p = "services/i18n.py"
s = open(p, encoding="utf-8").read()
i = s.find("def localize(")
j = s.find("def word(")
assert i > 0 and j > i
s = s[:i] + '''def localize(lang: str, text: str) -> str:
    if lang == "ru" or not lang:
        return text
    out = []
    for line in text.split("\\n"):
        plain = re.sub(r"^[^\\w]+", "", re.sub(r"<[^>]+>", "", line)).strip()
        if plain:
            for k in sorted(BY_RU, key=len, reverse=True):
                if k in plain:
                    line = line.replace(k, BY_RU[k].get(lang, k))
        out.append(line)
    return "\\n".join(out)


''' + s[j:]
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
