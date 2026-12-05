from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub('f"\U0001f4b0 <b>{r[\'price\']}$</b>")',
    'f"\U0001f4b0 <b>${TI.price(r[\'price\'])}</b>")', "price list")

sub('f"\U0001f4b0 <b>{r[\'price\']}$</b>\\n"',
    'f"\U0001f4b0 <b>${TI.price(r[\'price\'])}</b>\\n<code>{r[\'mint\']}</code>\\n"', "price inline")

sub('''async def cb_res(cb: CallbackQuery):
    await cb.answer()
    await render(cb.bot, cb.from_user.id, cb.message.chat.id,
                 f"{em('hist', '\u23f3')} <b>\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u044e \u043a\u0430\u0440\u0442\u043e\u0447\u043a\u0443</b> \u2026", kb_cancel())
    await show_card(cb.bot, cb.from_user.id, cb.message.chat.id, cb.data[4:])''',
'''async def cb_res(cb: CallbackQuery):
    try:
        await cb.answer()
    except Exception:
        pass
    chat_id = cb.from_user.id
    try:
        if cb.message and cb.message.chat:
            chat_id = cb.message.chat.id
    except Exception:
        pass
    await render(cb.bot, cb.from_user.id, chat_id,
                 f"{em('hist', '\u23f3')} <b>\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u044e \u043a\u0430\u0440\u0442\u043e\u0447\u043a\u0443</b> \u2026", kb_cancel())
    await show_card(cb.bot, cb.from_user.id, chat_id, cb.data[4:])''', "cb_res chat")

p.write_text(s, encoding="utf-8")
print("written")
