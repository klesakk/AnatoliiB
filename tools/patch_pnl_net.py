import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0'''
assert s.count(old) == 1, "pnl"
s = s.replace(old, '''    pnl = ((worth - spent) / spent * 100) if spent else 0.0''')

P.write_text(s, encoding="utf-8")
print("patched pnl net")
