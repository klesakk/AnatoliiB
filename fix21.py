p = "tg.py"
s = open(p, encoding="utf-8").read()
old = 'c.execute("INSERT INTO clients (email, telegram_id) VALUES (?,?)", (f"tg{uid}@local", uid))'
new = 'c.execute("INSERT OR IGNORE INTO clients (email, telegram_id) VALUES (?,?)", (f"tg{uid}@local", uid))'
assert old in s, "нет якоря"
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
