import pathlib
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''            if dex == "stonks-pump":
                print("buy curve", mint[:10], amt, flush=True)'''
assert s.count(old) == 1, "dex"
s = s.replace(old, '''            if not dex:
                try:
                    TT.bonding_data(mint)
                    dex = "stonks-pump"
                except Exception:
                    pass
            if dex == "stonks-pump":
                print("buy curve", mint[:10], amt, flush=True)''')
P.write_text(s, encoding="utf-8")
print("ok")
