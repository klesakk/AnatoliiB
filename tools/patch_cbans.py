from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")
a = '''async def cb_main(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    STATE_DATA.pop(cb.from_user.id, None)
    await cb.answer()
    await screen_main(cb.bot, cb.from_user.id, cb.message.chat.id)'''
b = '''async def cb_main(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    STATE_DATA.pop(cb.from_user.id, None)
    try:
        await cb.answer()
    except Exception:
        pass
    await screen_main(cb.bot, cb.from_user.id, cb.message.chat.id)'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
