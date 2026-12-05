from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")
a = '''    if len(data) < 12 and net == "ton":
        try:
            _t2 = _ton_candles(pool, tf, limit)
            if len(_t2) > len(data):
                data = _t2
        except Exception:
            pass'''
b = '''    if len(data) > 6:
        try:
            _s = sorted(c["c"] for c in data)
            _med = _s[len(_s) // 2]
            if _med > 0:
                data = [c for c in data if c["h"] <= _med * 6 and c["l"] >= _med / 6]
        except Exception:
            pass
    if len(data) < 3 and net == "ton":
        try:
            _t2 = _ton_candles(pool, tf, limit)
            if len(_t2) > len(data):
                data = _t2
        except Exception:
            pass'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
