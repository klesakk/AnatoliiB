import pathlib

P = pathlib.Path("db.py")
s = P.read_text(encoding="utf-8")
old = '''    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn'''
assert s.count(old) == 1, "db.connect"
s = s.replace(old, '''    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn''')
P.write_text(s, encoding="utf-8")
print("patched db")
