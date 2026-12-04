import pathlib
P = pathlib.Path("services/ton_trading.py")
s = P.read_text(encoding="utf-8")
old = '''    _PRESALE[mint] = out
    return out'''
assert s.count(old) == 1, "presale tail"
s = s.replace(old, '''    if not out:
        try:
            bonding_data(mint)
            out = mint
        except Exception:
            return out
    _PRESALE[mint] = out
    return out''')
P.write_text(s, encoding="utf-8")
print("patched presale")
