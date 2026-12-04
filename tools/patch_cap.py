import pathlib
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''def _same_addr(a, b) -> bool:'''
assert s.count(old) == 1, "anchor"
s = s.replace(old, '''MAX_OPEN = 8


def _open_count(cfg, uid: int) -> int:
    c = db.connect(cfg.db_path)
    try:
        cl = c.execute("SELECT id FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        if not cl:
            return 0
        return c.execute(
            "SELECT COUNT(*) FROM positions WHERE status = 'open'"
            " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)",
            (cl["id"],)).fetchone()[0]
    finally:
        c.close()


def _same_addr(a, b) -> bool:''')
old = '''                            if await asyncio.to_thread(_has_open, cfg, uid, mint):
                                continue'''
assert s.count(old) == 1, "has_open"
s = s.replace(old, '''                            if await asyncio.to_thread(_has_open, cfg, uid, mint):
                                continue
                            if await asyncio.to_thread(_open_count, cfg, uid) >= MAX_OPEN:
                                continue''')
P.write_text(s, encoding="utf-8")
print("patched cap")
