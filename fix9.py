p = "tg.py"
s = open(p, encoding="utf-8").read()
if s.count("credit_ref, uid, out") < 2:
    i = s.find('    note = (f"')
    assert i > 0, "нет якоря note"
    s = s[:i] + "    if out:\n        await asyncio.to_thread(credit_ref, uid, out)\n" + s[i:]
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("добавлено")
else:
    print("уже есть")
