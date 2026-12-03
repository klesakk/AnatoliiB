p = "tg.py"
L = open(p, encoding="utf-8").read().split("\n")

for i, l in enumerate(L):
    if l.startswith('    note = (f"'):
        if i >= 2 and L[i-1].strip().startswith("await asyncio.to_thread(credit_ref") and L[i-2].strip() == "if out:":
            del L[i-2:i]
            print("удалено из buy")
        break

s = "\n".join(L)
if s.count("credit_ref, uid, out") < 2:
    k = s.find('    note = (f"')
    assert k > 0, "нет note"
    s = s[:k] + "    if out:\n        await asyncio.to_thread(credit_ref, uid, out)\n" + s[k:]
    print("добавлено в close")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
