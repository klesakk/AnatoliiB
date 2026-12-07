import pathlib
p = pathlib.Path("services/positions.py"); L = p.read_text(encoding="utf-8").split("\n")
i = next(n for n, l in enumerate(L) if l.startswith("def _chain(row)"))
L[i:i] = [
    "def merge_open(conn, wallet_id: int, mint: str, add_raw: int, add_spent: int, dec=None):",
    '    """Усредняет открытую позицию по паре. Возвращает её id или None."""',
    "    r = conn.execute(",
    '        "SELECT id, amount_raw, spent_lamports FROM positions"',
    "        \" WHERE wallet_id = ? AND mint = ? AND status = 'open'\"",
    '        " ORDER BY id DESC LIMIT 1", (wallet_id, mint)).fetchone()',
    "    if not r:",
    "        return None",
    '    pid = int(r["id"])',
    '    amt = int(r["amount_raw"] or 0) + int(add_raw or 0)',
    '    sp = int(r["spent_lamports"] or 0) + int(add_spent or 0)',
    "    ep = None",
    "    if amt and dec:",
    "        ep = (sp / 1e9) / (amt / 10 ** int(dec))",
    "    conn.execute(",
    '        "UPDATE positions SET amount_raw=?, amount_start=?, spent_lamports=?,"',
    '        " spent_start=?, entry_price=?, token_decimals=? WHERE id=?",',
    "        (str(amt), str(amt), sp, sp, ep, dec, pid))",
    "    return pid",
    "",
]
p.write_text("\n".join(L), encoding="utf-8")

q = pathlib.Path("services/trading.py"); s = q.read_text(encoding="utf-8")
a = '''    conn.execute(
        "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start, spent_lamports, spent_start,"
        " entry_price, token_decimals, status) VALUES (?,?,?,?,?,?,?,?,'open')",
        (wallet_id, mint, str(out_raw), str(out_raw), lamports, lamports, ep, dec))
'''
b = '''    _mp = L.merge_open(conn, wallet_id, mint, out_raw, lamports, dec)
    if _mp is None:
        conn.execute(
            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start, spent_lamports, spent_start,"
            " entry_price, token_decimals, status) VALUES (?,?,?,?,?,?,?,?,'open')",
            (wallet_id, mint, str(out_raw), str(out_raw), lamports, lamports, ep, dec))
'''
assert s.count(a) == 1, s.count(a)
q.write_text(s.replace(a, b, 1), encoding="utf-8")
print("ok")
