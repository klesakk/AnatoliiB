import pathlib
P = pathlib.Path("services/exits_loop.py")
s = P.read_text(encoding="utf-8")
old = '''                    Pos.record_price(conn, r["mint"], (x / y) * (10 ** _dec) / 1e9)'''
assert s.count(old) == 1, "rec"
s = s.replace(old, '''                    Pos.record_price(conn, r["mint"], (x / y) * (10 ** _dec) / 1e9)
                    conn.commit()''')
P.write_text(s, encoding="utf-8")
print("fixed commit")
