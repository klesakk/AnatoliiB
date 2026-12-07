import pathlib
p = pathlib.Path("services/engines.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r("import services.limits as L", "import services.limits as L\nimport services.positions as P")
r('''            c.execute(
                "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                " spent_lamports, spent_start, status, source, source_addr)"
                " VALUES (?,?,?,?,?,?,'open',?,?)",
                (w["id"], mint, got, got, amt, amt, tag, src))
            c.commit()
            pid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
''',
'''            _mp = P.merge_open(c, w["id"], mint, got, amt)
            if _mp is None:
                c.execute(
                    "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                    " spent_lamports, spent_start, status, source, source_addr)"
                    " VALUES (?,?,?,?,?,?,'open',?,?)",
                    (w["id"], mint, got, got, amt, amt, tag, src))
                c.commit()
                pid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
            else:
                c.execute("UPDATE positions SET source=?, source_addr=? WHERE id=?",
                          (tag, src, _mp))
                c.commit()
                pid = _mp
''')
p.write_text(s, encoding="utf-8")

q = pathlib.Path("services/trading.py"); t = q.read_text(encoding="utf-8")
a = '''    conn.execute(
        "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start, spent_lamports, spent_start,"
        " status) VALUES (?,?,?,?,?,?,'open')",
        (wallet_id, mint, str(int(q["outAmount"])), str(int(q["outAmount"])), lamports, lamports))
'''
b = '''    if P.merge_open(conn, wallet_id, mint, int(q["outAmount"]), lamports) is None:
        conn.execute(
            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start, spent_lamports, spent_start,"
            " status) VALUES (?,?,?,?,?,?,'open')",
            (wallet_id, mint, str(int(q["outAmount"])), str(int(q["outAmount"])), lamports, lamports))
'''
assert t.count(a) == 1, t.count(a)
q.write_text(t.replace(a, b, 1), encoding="utf-8")
print("ok")
