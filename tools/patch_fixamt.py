import pathlib
p = pathlib.Path("/opt/pumprdr/tg.py")
s = p.read_text(encoding="utf-8")
old = """                            if old and v >= old:
                                return"""
new = """                            if old == v:
                                return"""
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
