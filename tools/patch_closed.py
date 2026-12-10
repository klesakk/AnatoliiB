p = "/opt/pumprdr/tg.py"
s = open(p).read()
old = '''    data = []
    closes = []'''
assert s.count(old) == 1
new = '''    if int(pos["amount_raw"] or 0) == 0 and int(pos["spent_start"] or 0) > 0:
        _ss1 = int(pos["spent_start"] or 0) / LAMPORTS
        _pl1 = int(pos.get("pnl_lamports") or 0) / LAMPORTS
        spent = _ss1
        tok = int(pos.get("amount_start") or 0) / (10 ** dec)
        worth = _ss1 + _pl1
        gross = worth
        pnl = (_pl1 / _ss1 * 100.0) if _ss1 else 0.0
    data = []
    closes = []'''
s = s.replace(old, new)
open(p, "w").write(s)
print("tg patched")
