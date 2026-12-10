import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = "Сколько TON тратить на один снайп? От 0.5 до 10."
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, "Сколько TON тратить на один снайп? От 0.005 до 10.", 1)
b = "    if not 0.5 <= val <= 10:\n"
assert s.count(b) == 1, ("b", s.count(b))
s = s.replace(b, "    if not 0.005 <= val <= 10:\n", 1)
c = "Допустимо от 0.5 до 10 TON."
assert s.count(c) == 1, ("c", s.count(c))
s = s.replace(c, "Допустимо от 0.005 до 10 TON.", 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
