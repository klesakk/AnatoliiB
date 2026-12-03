p = "tg.py"
out = []
n = 0
for line in open(p, encoding="utf-8"):
    if any("\u0400" <= ch <= "\u04ff" for ch in line):
        try:
            cand = line.encode("cp1251").decode("utf-8")
            if any("\u0400" <= ch <= "\u04ff" for ch in cand):
                out.append(cand)
                n += 1
                continue
        except Exception:
            pass
    out.append(line)
open(p, "w", encoding="utf-8").write("".join(out))
print("исправлено строк:", n)
