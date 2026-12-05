from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
if "bonding_data(mint)\n        _PRESALE[mint]" in s:
    print("already")
    raise SystemExit(0)
a = '''def presale_of(mint: str) -> str:
    hit = _PRESALE.get(mint)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    out = ""'''
b = '''def presale_of(mint: str) -> str:
    hit = _PRESALE.get(mint)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    try:
        bonding_data(mint)
        _PRESALE[mint] = (time.time(), mint)
        return mint
    except Exception:
        pass
    out = ""'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("ok")
