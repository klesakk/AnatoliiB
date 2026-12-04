import pathlib
P = pathlib.Path("services/ton_trading.py")
s = P.read_text(encoding="utf-8")
old = "        from pytoniq import LiteClient\n"
assert s.count(old) == 1, "lite import"
if 'getLogger("LiteClient")' not in s:
    s = s.replace(old, '        import logging\n        logging.getLogger("LiteClient").setLevel(logging.WARNING)\n' + old)
P.write_text(s, encoding="utf-8")
print("patched")
