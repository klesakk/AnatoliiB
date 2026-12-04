import pathlib
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''            slip = 1000 if liq and liq < 1000 else 500'''
assert s.count(old) == 1, "slip"
s = s.replace(old, '''            slip = 1000 if liq and liq < 1000 else 500
            try:
                base = TT.token_balance(w["address"], mint)
            except Exception:
                base = 0''')
old = '''            got = int(r.get("filled") or r.get("out_raw") or 0)'''
assert s.count(old) == 1, "got"
s = s.replace(old, '''            got = int(r.get("filled") or r.get("out_raw") or 0)
            if got <= 0:
                for _ in range(3):
                    time.sleep(1.2)
                    try:
                        got = TT.token_balance(w["address"], mint) - base
                    except Exception:
                        got = 0
                    if got > 0:
                        break''')
P.write_text(s, encoding="utf-8")
print("patched got")
