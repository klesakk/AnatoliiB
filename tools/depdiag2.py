import io, re
s = io.open("tg.py", encoding="utf-8").read()
starts = [(m.start(), m.group(1)) for m in re.finditer(r"\nasync def ([a-z_0-9]+)\(", s)]
print("=== TARGET FUNCS ===")
for idx, (pos, name) in enumerate(starts):
    end = starts[idx + 1][0] if idx + 1 < len(starts) else len(s)
    body = s[pos:end]
    low = body.lower()
    if "snipe" in low or "deployer" in low or "деплой" in low:
        print("\n---- line %d :: %s" % (s[:pos].count("\n") + 2, name))
        print(body[:9000])
print("\n=== DISPATCHERS ===")
for idx, (pos, name) in enumerate(starts):
    end = starts[idx + 1][0] if idx + 1 < len(starts) else len(s)
    body = s[pos:end]
    if body.count("cb.data") >= 3 or "CallbackQuery" in body:
        print("\n---- line %d :: %s" % (s[:pos].count("\n") + 2, name))
        print(body[:9000])
