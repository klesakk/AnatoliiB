from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub('''                        _r = TT.buy(c, cfg, o["wallet_id"], o["mint"], int(o["lamports"] or 0), oslip)
                        c.execute(''',
    '''                        if TT.is_curve(o["mint"]):
                            _r = TT.buy_curve(c, cfg, o["wallet_id"], o["mint"],
                                              int(o["lamports"] or 0), oslip, quick=True)
                        else:
                            _r = TT.buy(c, cfg, o["wallet_id"], o["mint"],
                                        int(o["lamports"] or 0), oslip, quick=True)
                        c.execute(''', "order buy curve")

sub('''                        _r = TT.sell_pct(c, cfg, o["wallet_id"], o["mint"], int(o["pct"] or 100), oslip)
                        if int(o["pct"] or 100) >= 100:
                            c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now')"
                                      " WHERE wallet_id = ? AND mint = ? AND status = 'open'",
                                      (o["wallet_id"], o["mint"]))
                            c.commit()''',
    '''                        _pc = int(o["pct"] or 100)
                        _r = TT.sell_pct(c, cfg, o["wallet_id"], o["mint"], _pc, oslip)
                        if _pc >= 100:
                            c.execute("UPDATE positions SET status = 'closed',"
                                      " closed_at = datetime('now'), amount_raw = '0'"
                                      " WHERE wallet_id = ? AND mint = ? AND status = 'open'",
                                      (o["wallet_id"], o["mint"]))
                            c.commit()
                        else:
                            for _p in c.execute("SELECT id, amount_raw, spent_lamports"
                                                " FROM positions WHERE wallet_id = ? AND mint = ?"
                                                " AND status = 'open'",
                                                (o["wallet_id"], o["mint"])).fetchall():
                                _a = int(_p["amount_raw"] or 0)
                                _sp = int(_p["spent_lamports"] or 0)
                                c.execute("UPDATE positions SET amount_raw = ?, spent_lamports = ?"
                                          " WHERE id = ?",
                                          (max(1, _a * (100 - _pc) // 100),
                                           max(1, _sp * (100 - _pc) // 100), _p["id"]))
                            c.commit()''', "order partial sell")
print("patched")
