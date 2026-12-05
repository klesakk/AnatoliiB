import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    _ic = {"5": "hist", "15": "bolt", "60": "trade", "240": "pos"}'''
assert s.count(old) == 1, "ic"
s = s.replace(old, '''    _ic = {"5": "diamond", "15": "bolt", "60": "trade", "240": "whale"}''')

P.write_text(s, encoding="utf-8")
print("patched icons2")
