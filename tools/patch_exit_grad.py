import pathlib
P = pathlib.Path("services/exits_loop.py")
s = P.read_text(encoding="utf-8")
old = '''            try:
                d = TT.bonding_data(r["mint"])
            except Exception:
                continue
            x, y, tax = d[1], d[3], int(d[5]) * 10
            if x <= 0 or y <= 0:
                continue
            net = (x * amount // (y + amount)) * (BPS - tax) // BPS
'''
assert s.count(old) == 1, "net calc"
s = s.replace(old, '''            try:
                d = TT.bonding_data(r["mint"])
            except Exception:
                d = None
            if d is None:
                try:
                    net = int(TT.quote_sell(r["mint"], amount)["ask_units"])
                except Exception:
                    continue
            else:
                x, y, tax = d[1], d[3], int(d[5]) * 10
                if x <= 0 or y <= 0:
                    continue
                net = (x * amount // (y + amount)) * (BPS - tax) // BPS
''')
P.write_text(s, encoding="utf-8")
print("patched")
