p = "tg.py"
s = open(p, encoding="utf-8").read()

def rep(old, new):
    global s
    assert old in s, "нет якоря: " + old[:45]
    s = s.replace(old, new, 1)

rep("LinkPreviewOptions, Message)", "LinkPreviewOptions, Message, FSInputFile)")

rep('COPY_PATH = os.path.join("data", "copy.json")',
    'COPY_PATH = os.path.join("data", "copy.json")\n'
    'BANNER = os.path.join("data", "banner.png")\n'
    'BANNER_MID: dict[int, int] = {}')

rep("@dp.message(CommandStart())",
r'''async def show_banner(bot: Bot, uid: int, chat_id: int):
    old = BANNER_MID.pop(uid, None)
    if old:
        try:
            await bot.delete_message(chat_id, old)
        except Exception:
            pass
    if not os.path.exists(BANNER):
        return
    try:
        msg = await bot.send_photo(chat_id, FSInputFile(BANNER),
                                   caption=f"{em('bolt','⚡️')} <b>PumpRadar</b> · терминал мемкоинов")
        BANNER_MID[uid] = msg.message_id
        MID.pop(uid, None)
    except Exception:
        pass


@dp.message(CommandStart())''')

rep('''    await screen_main(m.bot, m.from_user.id, m.chat.id)

@dp.message(Command("menu"))''',
'''    await show_banner(m.bot, m.from_user.id, m.chat.id)
    await screen_main(m.bot, m.from_user.id, m.chat.id)

@dp.message(Command("menu"))''')

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
