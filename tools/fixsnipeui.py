import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:50], s.count(a))
    s = s.replace(a, b, n)
r('<i>возраст минта до 45 минут · глубина пула не ниже порога · вердикт по ', '<i>возраст минта до 6 часов · глубина пула не ниже порога · вердикт по ')
r('Btn("0.005", "snipe:amt:5000000", "coin")', 'Btn("0.5", "snipe:amt:500000000", "coin")')
r('Btn("0.01", "snipe:amt:10000000", "coin")', 'Btn("1", "snipe:amt:1000000000", "coin")')
r('Btn("0.02", "snipe:amt:20000000", "coin")', 'Btn("2", "snipe:amt:2000000000", "coin")')
r('else "Сколько TON тратить на один снайп? От 0.005 до 5.")', 'else "Сколько TON тратить на один снайп? От 0.5 до 10.")')
r('    if not 0.001 <= val <= 10:', '    if not 0.5 <= val <= 10:')
r('Допустимо от 0.001 до 10 TON.', 'Допустимо от 0.5 до 10 TON.')
r('"amount": int(d.get("amount", 10_000_000)),', '"amount": int(d.get("amount", 500_000_000)),', 2)
r('''            f"статус: <b>{'включено' if c['on'] else 'выключено'}</b>\\n"''', '''            f"{em('bolt','⚡️')} <i>кривая берёт 0.1 TON на вход · налог 10% на выход · ниже 0.5 TON — минус</i>\\n{DIV}\\nстатус: <b>{'включено' if c['on'] else 'выключено'}</b>\\n"''')
p.write_text(s, encoding="utf-8"); print("patched")
