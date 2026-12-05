from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub('''        [Btn("Обновить", f"pr:{pid}", "bolt", "primary")],
        [Btn("Меню", "m:main", "home", "primary")]])''',
'''        [Btn("Обновить", f"pr:{pid}", "bolt", "primary")],
        [Btn("К позициям", "m:pos", "back", "primary")],
        [Btn("Меню", "m:main", "home", "primary")]])''', "pos card")

sub('''        kb2.append([Btn("Обновить", "m:pos", "set", "primary")])''',
'''        kb2.append([Btn("К позициям", "m:pos", "back", "primary"),
                    Btn("Обновить", "m:pos", "set", "primary")])''', "after sell")

p.write_text(s, encoding="utf-8")
print("written")
