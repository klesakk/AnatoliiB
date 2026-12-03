import glob
for p in glob.glob("*.py") + glob.glob("services/*.py"):
    try:
        s = open(p, encoding="utf-8").read()
    except Exception:
        continue
    out = []
    n = 0
    for line in s.splitlines(keepends=True):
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
    if n:
        open(p, "w", encoding="utf-8").write("".join(out))
        print(p, n)
