import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''            if len(_s0) >= 20:
                data = _s0'''
assert s.count(old) == 1, "cond"
s = s.replace(old, '''            if len(_s0) >= 2:
                data = _s0''')
P.write_text(s, encoding="utf-8")
print("fast5 ok")
