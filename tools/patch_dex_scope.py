import pathlib

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''    def work():
        c = db.connect(cfg.db_path)'''
assert s.count(old) == 1, "work scope"
s = s.replace(old, '''    def work():
        nonlocal dex
        c = db.connect(cfg.db_path)''')
P.write_text(s, encoding="utf-8")
print("patched dex scope")
