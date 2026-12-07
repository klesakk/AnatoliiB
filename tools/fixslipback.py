import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('''                     [Btn("Назад", "set:slip", "hist", "primary")]]))''',
  '''                     [Btn("Назад", f"res:{STATE_DATA.get(cb.from_user.id, {}).get('mint')}" if STATE_DATA.get(cb.from_user.id, {}).get("mint") else "set:slip", "hist", "primary")]]))''')
r('''                [Btn("Своё значение", "slipx", "set", "primary")],
                [Btn("Назад", "m:lim", "hist", "primary")]]''',
  '''                [Btn("Своё значение", "slipx", "set", "primary")],
                [Btn("Назад", f"res:{STATE_DATA.get(uid, {}).get('mint')}" if STATE_DATA.get(uid, {}).get("mint") else "m:lim", "hist", "primary")]]''')
r('''    back = STATE_DATA.get(cb.from_user.id, {}).pop("slip_back", None)
    if field == "slip" and back:''',
  '''    back = STATE_DATA.get(cb.from_user.id, {}).pop("slip_back", None)
    if field == "slip" and not back:
        back = STATE_DATA.get(cb.from_user.id, {}).get("mint")
    if field == "slip" and back:''')
r('''    back = STATE_DATA.get(uid, {}).pop("slip_back", None)
    if back:''',
  '''    back = STATE_DATA.get(uid, {}).pop("slip_back", None) or STATE_DATA.get(uid, {}).get("mint")
    if back:''')
p.write_text(s, encoding="utf-8")
print("ok")
