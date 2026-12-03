p = "tg.py"
L = open(p, encoding="utf-8").read().split("\n")
for i in range(len(L) - 2):
    if L[i].strip() == "if out:" and L[i+1].strip().startswith("await asyncio.to_thread(credit_ref"):
        nxt = L[i+2]
        if nxt.startswith('    note = (f"') and "{mint}" in nxt:
            L[i] = "        if out:"
            L[i+1] = "            await asyncio.to_thread(credit_ref, uid, out)"
            print("отступы поправлены, строка", i + 1)
s = "\n".join(L)
if "out_raw" not in s:
    old = "        sig, _ = await asyncio.to_thread(work)"
    if old in s:
        s = s.replace(old, "        sig, out_raw = await asyncio.to_thread(work)\n        out = out_raw / LAMPORTS", 1)
        print("добавлено определение out")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
