import pathlib
P = pathlib.Path("services/positions.py")
s = P.read_text(encoding="utf-8")
old = '''    if _chain(row) == "ton":
        try:
            return TT.quote_sell(row["mint"], int(row["amount_raw"]))["ask_units"] / 1e9
        except Exception:
            return 0.0'''
assert s.count(old) == 1, "current_value"
s = s.replace(old, '''    if _chain(row) == "ton":
        try:
            amt = int(row["amount_raw"])
            if TT.is_curve(row["mint"]):
                return TT.quote_sell_curve(row["mint"], amt)["net"] / 1e9
            return TT.quote_sell(row["mint"], amt)["ask_units"] / 1e9
        except Exception:
            return 0.0''')
P.write_text(s, encoding="utf-8")
print("patched")
