import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
a = "    if v < 0 or v > 1_000_000:"
assert s.count(a) == 1
p.write_text(s.replace(a, "    if v < 0 or v > 20_000_000:", 1), encoding="utf-8")
print("cap ok")
