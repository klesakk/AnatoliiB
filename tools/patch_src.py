import pathlib
E = pathlib.Path("services/engines.py")
s = E.read_text(encoding="utf-8")
old = '''            c.execute(
                "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                " spent_lamports, spent_start, status) VALUES (?,?,?,?,?,?,'open')",
                (w["id"], mint, got, got, amt, amt))'''
assert s.count(old) == 1, "insert"
s = s.replace(old, '''            c.execute(
                "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                " spent_lamports, spent_start, status, source)"
                " VALUES (?,?,?,?,?,?,'open',?)",
                (w["id"], mint, got, got, amt, amt, tag))''')
E.write_text(s, encoding="utf-8")

T = pathlib.Path("tg.py")
s = T.read_text(encoding="utf-8")
old = '''            r = c.execute("SELECT id, mint, amount_raw, entry_price, spent_lamports FROM positions"'''
assert s.count(old) == 1, "select"
s = s.replace(old, '''            r = c.execute("SELECT id, mint, amount_raw, entry_price, spent_lamports,"
                          " source FROM positions"''')
old = r'''    cap = (f"{em('drop', '💧')} <b>получено · {sym}</b>\n{DIV}\n"'''
assert s.count(old) == 1, "head"
s = s.replace(old, r'''    _src = ((pos.get("source") if pos else "") or "")
    _lbl = (" · <i>снайп</i>" if _src == "снайп"
            else " · <i>копия</i>" if _src else "")
    cap = (f"{em('drop', '💧')} <b>получено · {sym}</b>{_lbl}\n{DIV}\n"''')
old = '''    cap += f"<code>{short(addr, 6)}</code>"'''
assert s.count(old) == 1, "foot"
s = s.replace(old, '''    cap += f"<code>{short(mint, 6)}</code>"''')
T.write_text(s, encoding="utf-8")
print("patched src")
