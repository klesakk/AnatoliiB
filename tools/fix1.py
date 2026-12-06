import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
a = "На снайпах наш 1% выключен, мы не берём ничего.</i>"
assert s.count(a) == 1
p.write_text(s.replace(a, "</i>", 1), encoding="utf-8")
print("ok")
