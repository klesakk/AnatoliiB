from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''def Btn(text, data=None, icon=None, style=None, url=None, sw=None, lang=None):
    text = i18n.localize(lang or CUR["v"], text)''',
    '''def Btn(text, data=None, icon=None, style=None, url=None, sw=None, lang=None,
        cp=None):
    from aiogram.types import CopyTextButton
    text = i18n.localize(lang or CUR["v"], text)''',
    "btn sig")

sub('''    elif sw is not None:
        base["switch_inline_query_current_chat"] = sw
    else:''',
    '''    elif sw is not None:
        base["switch_inline_query_current_chat"] = sw
    elif cp is not None:
        base["copy_text"] = CopyTextButton(text=str(cp))
    else:''',
    "btn copy")

sub('''             Btn("\u0410\u0434\u0440\u0435\u0441", f"addr:{mint}", "logo", "primary"),''',
    '''             Btn("\u0410\u0434\u0440\u0435\u0441", None, "logo", "primary",
                 None, None, None, mint),''',
    "card addr")

sub('''        [Btn("\u041e\u0431\u043d\u043e\u0432\u0438\u0442\u044c", f"pr:{pid}", "bolt", "primary")],
        [Btn("\u041c\u0435\u043d\u044e", "m:main", "home", "primary")]])
    asyncio.create_task(_warm(pid))''',
    '''        [Btn("\u041e\u0431\u043d\u043e\u0432\u0438\u0442\u044c", f"pr:{pid}", "bolt", "primary")],
        [Btn("\u041c\u0435\u043d\u044e", "m:main", "home", "primary")]])
    if m.get("mint"):
        _kr = list(kb.inline_keyboard)
        _kr.insert(len(_kr) - 1,
                   [Btn("\u0410\u0434\u0440\u0435\u0441", None, "logo", "primary",
                        None, None, None, m["mint"])])
        kb = InlineKeyboardMarkup(inline_keyboard=_kr)
    asyncio.create_task(_warm(pid))''',
    "pos addr")

p.write_text(s, encoding="utf-8")
print("ok")
