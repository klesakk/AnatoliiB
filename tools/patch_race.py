from pathlib import Path

p = Path("services/exits_loop.py")
s = p.read_text(encoding="utf-8")
if "why_trail" in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''                  l.stop_loss_pct AS sl, l.take_profit_pct AS tp''',
    '''                  l.stop_loss_pct AS sl, l.take_profit_pct AS tp, l.trail_pct AS tr''',
    "query")

sub('''        for r in _open(conn):
            sl, tp = float(r["sl"] or 0), float(r["tp"] or 0)''',
    '''        for r in _open(conn):
            sl, tp = float(r["sl"] or 0), float(r["tp"] or 0)
            why_trail = False''', "init")

sub('''                try:
                    _dec = int(r["token_decimals"] or 9)
                    Pos.record_price(conn, r["mint"], (x / y) * (10 ** _dec) / 1e9)
                    conn.commit()
                except Exception:
                    pass
                gross = x * amount // (y + amount)
                net = gross * (BPS - tax) // BPS''',
    '''                px = 0.0
                try:
                    _dec = int(r["token_decimals"] or 9)
                    px = (x / y) * (10 ** _dec) / 1e9
                    Pos.record_price(conn, r["mint"], px)
                    conn.commit()
                except Exception:
                    px = 0.0
                gross = x * amount // (y + amount)
                net = gross * (BPS - tax) // BPS
                tr = float(r["tr"] or 0)
                if tr > 0 and px > 0:
                    peak = float(r["peak_price"] or 0)
                    if px > peak:
                        peak = px
                        conn.execute("UPDATE positions SET peak_price = ? WHERE id = ?",
                                     (peak, r["id"]))
                        conn.commit()
                    if peak > 0 and px <= peak * (1 - tr / 100):
                        why_trail = True''', "trail")

sub('''            if sl <= 0 and tp <= 0:
                continue
            why = _why(int(r["spent_lamports"] or 0), gross, sl, tp)''',
    '''            if sl <= 0 and tp <= 0 and not why_trail:
                continue
            why = "trail" if why_trail else _why(int(r["spent_lamports"] or 0), gross, sl, tp)''',
    "decide")

sub(''' if why == "stop" else ''',
    ''' if why == "stop" else ("\\u0442\\u0440\\u0435\\u0439\\u043b" if why == "trail" else ''',
    "label")

p.write_text(s, encoding="utf-8")
print("ok")
