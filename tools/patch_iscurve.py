import pathlib
T = pathlib.Path("services/ton_trading.py")
s = T.read_text(encoding="utf-8")
old = '''def is_curve(mint: str) -> bool:
    try:
        return presale_of(mint) == ton.addr_friendly(mint)
    except Exception:
        return False'''
assert s.count(old) == 1, "is_curve"
s = s.replace(old, '''def is_curve(mint: str) -> bool:
    """Токен на кривой, если его контракт отвечает на get_bonding_data."""
    try:
        bonding_data(mint)
        return True
    except Exception:
        return False''')
T.write_text(s, encoding="utf-8")
print("patched")
