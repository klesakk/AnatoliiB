import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = '''                                            m["entry_ton"], m["px_ton"],
                                            m["ohlc"], m["dur"], "", info,
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''                                            0.0, 0.0,
                                            None, m["dur"], "", info,
'''
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
