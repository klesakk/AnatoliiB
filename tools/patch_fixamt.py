from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")
a = '''                            r2 = c.execute("SELECT amount_raw FROM positions WHERE id = ?",
                                           (p,)).fetchone()
                            old = int(r2["amount_raw"] or 0) if r2 else 0
                            if old == v:
                                return'''
b = '''                            r2 = c.execute("SELECT amount_raw, base_bal FROM positions"
                                           " WHERE id = ?", (p,)).fetchone()
                            old = int(r2["amount_raw"] or 0) if r2 else 0
                            v = v - int((r2["base_bal"] if r2 else 0) or 0)
                            if v <= 0 or old == v:
                                return'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
