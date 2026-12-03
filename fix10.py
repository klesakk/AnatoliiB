p = "tg.py"
L = open(p, encoding="utf-8").read().split("\n")
n = 0
for i, l in enumerate(L):
    if l.startswith("await asyncio.to_thread(credit_ref"):
        L[i] = "        " + l
        n += 1
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("выправлено:", n)
