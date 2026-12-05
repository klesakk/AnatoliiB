from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
a = '''    got = have_tk
    time.sleep(0.5)
        try:
            got = token_balance(row["address"], mint)
        except Exception:
            continue
        if got < have_tk:
            break'''
b = '''    got = have_tk
    time.sleep(0.5)
    try:
        got = token_balance(row["address"], mint)
    except Exception:
        got = have_tk'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("ok")
