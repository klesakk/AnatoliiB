from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")
if "same >= 2" in s:
    print("already tg")
else:
    a = '''            for _ in range(38):
                try:
                    have = TT.token_balance(addr, mint)
                except Exception:
                    have = 0
                if have > 0:
                    try:
                        dec = int(TT.token_meta(mint).get("decimals") or 9)
                    except Exception:
                        dec = 9
                    ep = Pos.entry_price(int(lamports), have, dec)
                    c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?,"
                              " spent_start = ?, entry_price = ?, token_decimals = ?,"
                              " status = 'open' WHERE id = ?",
                              (have, have, int(lamports), ep, dec, pid))
                    c.commit()
                    return have
                time.sleep(0.8)'''
    b = '''            best, same = 0, 0
            for _ in range(30):
                try:
                    have = TT.token_balance(addr, mint)
                except Exception:
                    have = 0
                if have > best:
                    best, same = have, 0
                elif best > 0 and have == best:
                    same += 1
                    if same >= 2:
                        break
                time.sleep(0.7)
            have = best
            if have > 0:
                try:
                    dec = int(TT.token_meta(mint).get("decimals") or 9)
                except Exception:
                    dec = 9
                ep = Pos.entry_price(int(lamports), have, dec)
                c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?,"
                          " spent_start = ?, entry_price = ?, token_decimals = ?,"
                          " status = 'open' WHERE id = ?",
                          (have, have, int(lamports), ep, dec, pid))
                c.commit()
                return have'''
    assert s.count(a) == 1, s.count(a)
    p.write_text(s.replace(a, b), encoding="utf-8")
    print("ok tg")

p2 = Path("services/exits_loop.py")
s2 = p2.read_text(encoding="utf-8")
if "AS age" in s2:
    print("already exits")
else:
    a2 = '''                  l.stop_loss_pct AS sl, l.take_profit_pct AS tp, l.trail_pct AS tr'''
    b2 = '''                  l.stop_loss_pct AS sl, l.take_profit_pct AS tp, l.trail_pct AS tr,
                  (julianday('now') - julianday(p.opened_at)) * 86400 AS age'''
    assert s2.count(a2) == 1, s2.count(a2)
    s2 = s2.replace(a2, b2)
    a3 = '''            why_trail = False'''
    b3 = '''            why_trail = False
            if (r["age"] or 99) < 20:
                continue'''
    assert s2.count(a3) == 1, s2.count(a3)
    p2.write_text(s2.replace(a3, b3), encoding="utf-8")
    print("ok exits")
