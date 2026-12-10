import io
p = "services/engines.py"
s = io.open(p, encoding="utf-8").read()
a = "                            if _amt < 500_000_000:\n                                continue\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, "                            if _amt < 5_000_000:\n                                continue\n", 1)
b = '''                            _mt = int(u.get("max_tax", 0))
                            if _mt > 0 and _tax > _mt:
                                continue
'''
assert s.count(b) == 1, ("b", s.count(b))
s = s.replace(b, '''                            _mt = int(u.get("max_tax", 0))
                            if _tax > _mt:
                                continue
''', 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "tg.py"
s2 = io.open(p2, encoding="utf-8").read()
c = '"max_tax": int(d.get("max_tax", 500))'
assert s2.count(c) == 1, ("c", s2.count(c))
s2 = s2.replace(c, '"max_tax": int(d.get("max_tax", 0))', 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
