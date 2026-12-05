from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''        [Btn("\u041e\u0431\u043d\u043e\u0432\u0438\u0442\u044c", f"pr:{pid}", "bolt", "primary")],
        [Btn("\u041c\u0435\u043d\u044e", "m:main", "home", "primary")]])''',
    '''        [Btn("\u041e\u0431\u043d\u043e\u0432\u0438\u0442\u044c", f"pr:{pid}", "bolt", "primary")],
        [Btn("\u041a \u043f\u043e\u0437\u0438\u0446\u0438\u044f\u043c", "m:pos", "pos", "primary")],
        [Btn("\u041c\u0435\u043d\u044e", "m:main", "home", "primary")]])''', "card back")

sub('''    if pct >= 100:
        _kb = InlineKeyboardMarkup(inline_keyboard=[
            [Btn("\u041c\u0435\u043d\u044e", "m:main", "home", "primary")]])''',
    '''    if pct >= 100:
        _kb = InlineKeyboardMarkup(inline_keyboard=[
            [Btn("\u041a \u043f\u043e\u0437\u0438\u0446\u0438\u044f\u043c", "m:pos", "pos", "primary")],
            [Btn("\u041c\u0435\u043d\u044e", "m:main", "home", "primary")]])''', "exit back")

p.write_text(s, encoding="utf-8")
print("ok")
