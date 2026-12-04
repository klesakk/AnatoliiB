import pathlib
P = pathlib.Path("services/exits_loop.py")
s = P.read_text(encoding="utf-8")
old = '''            net = (x * amount // (y + amount)) * (BPS - tax) // BPS
            why = _why(int(r["spent_lamports"] or 0), net, sl, tp)'''
assert s.count(old) == 1, "why"
s = s.replace(old, '''            gross = x * amount // (y + amount)
            net = gross * (BPS - tax) // BPS
            why = _why(int(r["spent_lamports"] or 0), gross, sl, tp)''')
P.write_text(s, encoding="utf-8")
print("patched exits")
