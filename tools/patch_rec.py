import pathlib
P = pathlib.Path("services/exits_loop.py")
s = P.read_text(encoding="utf-8")
old = '''                  w.client_id, c.telegram_id,'''
assert s.count(old) == 1, "select"
s = s.replace(old, '''                  w.client_id, c.telegram_id, p.token_decimals,''')
old = '''            gross = x * amount // (y + amount)'''
assert s.count(old) == 1, "gross"
s = s.replace(old, '''            try:
                _dec = int(r["token_decimals"] or 9)
                Pos.record_price(conn, r["mint"], (x / y) * (10 ** _dec) / 1e9)
            except Exception:
                pass
            gross = x * amount // (y + amount)''')
old = '''import services.ton_trading as TT'''
assert s.count(old) == 1, "import"
s = s.replace(old, '''import services.positions as Pos
import services.ton_trading as TT''')
P.write_text(s, encoding="utf-8")
print("patched exits")
