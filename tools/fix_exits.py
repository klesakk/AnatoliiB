import pathlib
P = pathlib.Path("services/exits_loop.py")
s = P.read_text(encoding="utf-8")
old = '''            if d is None:
                try:
                    net = int(TT.quote_sell(r["mint"], amount)["ask_units"])
                except Exception:
                    continue
            else:
                x, y, tax = d[1], d[3], int(d[5]) * 10
                if x <= 0 or y <= 0:
                    continue
                try:
                _dec = int(r["token_decimals"] or 9)
                Pos.record_price(conn, r["mint"], (x / y) * (10 ** _dec) / 1e9)
            except Exception:
                pass
            gross = x * amount // (y + amount)
            net = gross * (BPS - tax) // BPS
            why = _why(int(r["spent_lamports"] or 0), gross, sl, tp)'''
assert s.count(old) == 1, "block"
s = s.replace(old, '''            if d is None:
                try:
                    net = int(TT.quote_sell(r["mint"], amount)["ask_units"])
                except Exception:
                    continue
                gross = net
            else:
                x, y, tax = d[1], d[3], int(d[5]) * 10
                if x <= 0 or y <= 0:
                    continue
                try:
                    _dec = int(r["token_decimals"] or 9)
                    Pos.record_price(conn, r["mint"], (x / y) * (10 ** _dec) / 1e9)
                except Exception:
                    pass
                gross = x * amount // (y + amount)
                net = gross * (BPS - tax) // BPS
            why = _why(int(r["spent_lamports"] or 0), gross, sl, tp)''')
P.write_text(s, encoding="utf-8")
print("fixed")
