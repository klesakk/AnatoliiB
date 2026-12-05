from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
if "quote_sell(mint, 10 ** 6" in s:
    print("already")
    raise SystemExit(0)
a = '''def is_curve(mint: str) -> bool:
    hit = _CURVE_C.get(mint)
    if hit and time.time() - hit[0] < 120:
        return hit[1]
    try:
        bonding_data(mint)
        ok = True
    except Exception:
        ok = False
    _CURVE_C[mint] = (time.time(), ok)
    return ok'''
b = '''def is_curve(mint: str) -> bool:
    hit = _CURVE_C.get(mint)
    if hit and time.time() - hit[0] < 120:
        return hit[1]
    ok = False
    try:
        bonding_data(mint)
        try:
            quote_sell(mint, 10 ** 6, 1500)
            ok = False
        except Exception:
            ok = True
    except Exception:
        ok = False
    _CURVE_C[mint] = (time.time(), ok)
    return ok'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")

p2 = Path("services/exits_loop.py")
s2 = p2.read_text(encoding="utf-8")
a2 = '''            conn.execute("UPDATE positions SET status = 'closed' WHERE id = ?", (r["id"],))'''
b2 = '''            conn.execute("UPDATE positions SET status = 'closed',"
                         " closed_at = datetime('now'), pnl_lamports = ? WHERE id = ?",
                         (int(net) - int(r["spent_lamports"] or 0), r["id"]))'''
assert s2.count(a2) == 1, s2.count(a2)
p2.write_text(s2.replace(a2, b2), encoding="utf-8")
print("ok")
