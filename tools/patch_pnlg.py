import pathlib
P = pathlib.Path("services/positions.py")
s = P.read_text(encoding="utf-8")
old = '''    v = current_value(rpc, row)'''
assert s.count(old) == 1, "pnl base"
s = s.replace(old, '''    v = current_gross(rpc, row)''')
P.write_text(s, encoding="utf-8")
print("patched")
