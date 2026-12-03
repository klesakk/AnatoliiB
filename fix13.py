p = "tg.py"
s = open(p, encoding="utf-8").read()
old = "        sig, _ = await asyncio.to_thread(work)"
if old in s and "sig, out_raw = await asyncio.to_thread(work)" not in s:
    s = s.replace(old, "        sig, out_raw = await asyncio.to_thread(work)\n        out = out_raw / LAMPORTS", 1)

L = s.split("\n")
i = 0
while i < len(L):
    if L[i].startswith("await asyncio.to_thread(credit_ref"):
        prev = L[i-1].strip() if i > 0 else ""
        base = 8 if prev == "else:" else 4
        L[i] = " " * (base + 4) + L[i].strip()
        if prev != "if out:":
            L.insert(i, " " * base + "if out:")
            i += 1
        else:
            L[i-1] = " " * base + "if out:"
    i += 1

open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("готово")
