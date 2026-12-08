import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
i = s.index("async def show_card(")
j = s.index("\n@dp.message(", i)
seg = s[i:j]
assert seg.count("preview=preview") == 3, ("prev", seg.count("preview=preview"))
s = s[:i] + seg.replace("preview=preview", "preview=None") + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
