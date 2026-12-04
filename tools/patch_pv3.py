import pathlib
P = pathlib.Path("services/positions.py")
s = P.read_text(encoding="utf-8")

old = '''def _amt(row) -> int:'''
assert s.count(old) == 1, "amt"
s = s.replace(old, '''def _get(row, key, default=None):
    try:
        return row[key]
    except (IndexError, KeyError, TypeError):
        return default


def _amt(row) -> int:''')

old = '''    amt = _amt(row)
    if amt <= 0:
        return 0.0
    mint = row["mint"]'''
assert s.count(old) == 1, "body"
s = s.replace(old, '''    amt = _amt(row)
    mint = _get(row, "mint")
    if amt <= 0 or not mint:
        return 0.0''')
P.write_text(s, encoding="utf-8")
print("patched")
