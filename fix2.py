p = "tg.py"
L = open(p, encoding="utf-8").read().split("\n")
i = next(k for k, l in enumerate(L) if "def notify_admin" in l)
j = i
while j < len(L) and (j == i or not L[j].strip() or L[j].startswith("    ")):
    j += 1
L[i:j] = [l[4:] if l.startswith("    ") else l for l in L[i:j]]
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("fixed", i + 1, "to", j)
