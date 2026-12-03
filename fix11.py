p = "tg.py"
s = open(p, encoding="utf-8").read()

bad = '        if out:\n            await asyncio.to_thread(credit_ref, uid, out)\n'
if bad in s:
    s = s.replace(bad, "", 1)
    print("убрал из buy")

i = s.find('"<b>Закрыто</b>"')
assert i > 0, "нет якоря Закрыто"
i = s.rfind("\n", 0, i) + 1
s = s[:i] + "    if out:\n        await asyncio.to_thread(credit_ref, uid, out)\n" + s[i:]
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("добавил в close")
