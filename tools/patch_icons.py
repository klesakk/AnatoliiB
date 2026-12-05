import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''    rows = [[Btn(lbl, "cr:%d:%s" % (pid, code), "hist", "danger" if code == tf else "primary")
             for lbl, code in (("5м", "5"), ("15м", "15"), ("1ч", "60"), ("6ч", "240"))]]
    rows.append([Btn("Продать", "sl:%d" % pid, "sell", "danger"),
                 Btn("Докупить", "ad:%d" % pid, "buy", "success")])
    rows.append([Btn("Обновить", "cr:%d:%s" % (pid, tf), "set", "primary"),
                 Btn("Назад", "pr:%d" % pid, "home", "primary")])'''
assert s.count(old) == 1, "chart kb"
s = s.replace(old, '''    _ic = {"5": "hist", "15": "bolt", "60": "trade", "240": "pos"}
    rows = [[Btn(lbl, "cr:%d:%s" % (pid, code), _ic.get(code, "hist"),
                 "danger" if code == tf else "primary")
             for lbl, code in (("5м", "5"), ("15м", "15"), ("1ч", "60"), ("6ч", "240"))]]
    rows.append([Btn("Продать", "sl:%d" % pid, "sell", "danger"),
                 Btn("Докупить", "ad:%d" % pid, "buy", "success")])
    rows.append([Btn("Обновить", "cr:%d:%s" % (pid, tf), "star", "primary"),
                 Btn("Назад", "pr:%d" % pid, "back", "primary")])''')

old = '''        [Btn("25%", f"sp:25:{pid}", "coin", "primary"), Btn("50%", f"sp:50:{pid}", "coin", "primary"),
         Btn("100%", f"sp:100:{pid}", "coin", "danger")],
        [Btn("График", f"ch:{pid}", "hist", "primary"),
         Btn("Лимиты", "m:lim", "set", "primary")],
        [Btn("Обновить", f"pr:{pid}", "set", "primary")],'''
assert s.count(old) == 1, "card kb"
s = s.replace(old, '''        [Btn("25%", f"sp:25:{pid}", "coin", "primary"), Btn("50%", f"sp:50:{pid}", "whale", "primary"),
         Btn("100%", f"sp:100:{pid}", "drop", "danger")],
        [Btn("График", f"ch:{pid}", "hist", "primary"),
         Btn("Лимиты", "m:lim", "shield", "primary")],
        [Btn("Обновить", f"pr:{pid}", "bolt", "primary")],''')

P.write_text(s, encoding="utf-8")
print("patched icons")
