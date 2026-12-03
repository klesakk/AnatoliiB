p = "services/i18n.py"
s = open(p, encoding="utf-8").read()
old = '''def word(lang: str, ru: str) -> str:
    return BY_RU.get(ru, {}).get(lang, ru)'''
new = '''def word(lang: str, ru: str) -> str:
    if ru in BY_RU:
        return BY_RU[ru].get(lang, ru)
    low = ru.lower()
    for k, v in BY_RU.items():
        if k.lower() == low:
            return v.get(lang, ru)
    return ru'''
assert old in s, "нет якоря word"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
