import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''            try:
                cur = 0.0
                try:
                    _pt = Pos.current_price_ton(p)
                except Exception:
                    _pt = 0.0
                if _pt > 0 and _usd:
                    cur = _pt * _usd
                else:
                    snap = TI.snapshot(p["mint"])
                    cur = snap.get("price") or 0
                ent = float(p["entry_price"] or 0)'''
assert s.count(old) == 1, "calc"
s = s.replace(old, '''            try:
                cur = 0.0
                try:
                    snap = TI.snapshot(p["mint"])
                    cur = snap.get("price") or 0
                except Exception:
                    cur = 0.0
                if not cur:
                    try:
                        _pt = Pos.current_price_ton(p)
                    except Exception:
                        _pt = 0.0
                    if _pt > 0 and _usd:
                        cur = _pt * _usd
                ent = float(p["entry_price"] or 0)''')

P.write_text(s, encoding="utf-8")
print("patched list speed")
