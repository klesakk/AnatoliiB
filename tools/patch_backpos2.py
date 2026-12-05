from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")
a = '''        kb2.append([Btn("К позициям", "m:pos", "back", "primary"),
                    Btn("Обновить", "m:pos", "set", "primary")])'''
b = '''        kb2.append([Btn("Обновить", "m:pos", "set", "primary")])'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
