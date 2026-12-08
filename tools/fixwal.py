import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)

r('''def ensure_client(c, tg_id: int, ref: int | None = None):
    row = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (tg_id,)).fetchone()
    if row:
        return row
    c.execute("INSERT INTO clients (email, telegram_id, referred_by) VALUES (?,?,?)",
          (f"tg{tg_id}@local", tg_id, ref))
    c.commit()
    return c.execute("SELECT * FROM clients WHERE telegram_id = ?", (tg_id,)).fetchone()''',
'''def ensure_client(c, tg_id: int, ref: int | None = None):
    q = ("SELECT * FROM clients WHERE telegram_id = ?"
         " ORDER BY (SELECT COUNT(*) FROM wallets w WHERE w.client_id = clients.id) DESC, id"
         " LIMIT 1")
    row = c.execute(q, (tg_id,)).fetchone()
    if row:
        return row
    try:
        c.execute("INSERT INTO clients (email, telegram_id, referred_by) VALUES (?,?,?)",
                  (f"tg{tg_id}@local", tg_id, ref))
        c.commit()
    except Exception:
        try:
            c.rollback()
        except Exception:
            pass
    return c.execute(q, (tg_id,)).fetchone()''')

r('''async def has_wallet(uid: int) -> bool:
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return bool(W.list_for(c, cl["id"]))
        finally:
            c.close()
    return await asyncio.to_thread(work)''',
'''_HW: dict = {}
_HW_AT: dict = {}


def hw_drop(uid: int) -> None:
    _HW.pop(uid, None)
    _HW_AT.pop(uid, None)


async def has_wallet(uid: int) -> bool:
    hit = _HW.get(uid)
    if hit is not None and time.time() - _HW_AT.get(uid, 0) < 20:
        return hit

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return bool(W.list_for(c, cl["id"]))
        finally:
            c.close()
    val = await asyncio.to_thread(work)
    _HW[uid] = val
    _HW_AT[uid] = time.time()
    return val''')
p.write_text(s, encoding="utf-8")
print("ok")
