from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")
a = '''    if not data and hit and hit[1]:
        return hit[1]'''
b = '''    if len(data) < 12 and net == "ton":
        try:
            _t2 = _ton_candles(pool, tf, limit)
            if len(_t2) > len(data):
                data = _t2
        except Exception:
            pass
    if not data and hit and hit[1]:
        return hit[1]'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
