import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    dec = int(pos.get("token_decimals") or meta.get("decimals") or 9)'''
assert s.count(old) == 1, "dec"
s = s.replace(old, '''    dec = int(meta.get("decimals") or pos.get("token_decimals") or 9)''')

old = '''    if usd and px:
        worth = (tok * px / usd) * 0.975
    else:
        worth = spent
    pnl = ((worth - spent) / spent * 100) if spent else 0.0'''
assert s.count(old) == 1, "worth"
s = s.replace(old, '''    worth = 0.0
    try:
        worth = float(await asyncio.to_thread(Pos.current_value, None, pos))
    except Exception:
        worth = 0.0
    if worth <= 0 and usd and px:
        worth = (tok * px / usd) * 0.975
    if worth <= 0:
        worth = spent
    try:
        gross = float(await asyncio.to_thread(Pos.current_gross, None, pos))
    except Exception:
        gross = 0.0
    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0''')
P.write_text(s, encoding="utf-8")
print("patched metrics")
