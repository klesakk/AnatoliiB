from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''    def _w():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return Wt.fav_has(c, cl["id"], mint), int(_limits(c, cl["id"]).get("slippage_bps") or 800)
        finally:
            c.close()
    is_fav, slip_bps = await asyncio.to_thread(_w)''',
    '''    def _w():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            _r = c.execute("SELECT id FROM positions WHERE status = 'open' AND mint = ?"
                           " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)"
                           " ORDER BY id DESC LIMIT 1", (mint, cl["id"])).fetchone()
            return (Wt.fav_has(c, cl["id"], mint),
                    int(_limits(c, cl["id"]).get("slippage_bps") or 800),
                    int(_r[0]) if _r else 0)
        finally:
            c.close()
    is_fav, slip_bps, _opid = await asyncio.to_thread(_w)''',
    "card pid")

sub('''    tf = STATE_DATA.get(uid, {}).get("tf", "15")
    if _soon:''',
    '''    tf = STATE_DATA.get(uid, {}).get("tf", "15")
    if _opid:
        rows.insert(0, [Btn("\u041a \u043f\u043e\u0437\u0438\u0446\u0438\u0438 #%d" % _opid,
                            "pr:%d" % _opid, "back", "primary")])
    if _soon:''',
    "card back")

p.write_text(s, encoding="utf-8")
print("ok")
