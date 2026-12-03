p = "tg.py"
s = open(p, encoding="utf-8").read()

i = s.find("async def render(")
j = s.find("def is_admin(")
assert i > 0 and j > i
s = s[:i] + r'''async def render(bot: Bot, chat_id: int, uid: int, text: str, kb=None, preview=None):
    mid = MID.get(uid)
    body = text
    for attempt in (0, 1):
        if mid:
            try:
                await bot.edit_message_caption(chat_id=chat_id, message_id=mid,
                                               caption=body, reply_markup=kb)
                return
            except TelegramBadRequest as e:
                low = str(e).lower()
                if "not modified" in low:
                    return
                if "emoji" in low or "entit" in low:
                    body = strip_emoji(text)
                    continue
                if "no caption" in low or "not a" in low:
                    try:
                        await bot.edit_message_text(chat_id=chat_id, message_id=mid,
                                                    text=body, reply_markup=kb)
                        return
                    except TelegramBadRequest as e2:
                        if "not modified" in str(e2).lower():
                            return
                mid = None
        if len(body) <= 1000 and os.path.exists(BANNER):
            m = await bot.send_photo(chat_id, FSInputFile(BANNER), caption=body, reply_markup=kb)
        else:
            lp = LinkPreviewOptions(url=preview, prefer_large_media=True) if preview else None
            m = await bot.send_message(chat_id, body, reply_markup=kb, link_preview_options=lp)
        MID[uid] = m.message_id
        return

''' + s[j:]

s = s.replace("    await show_banner(m.bot, m.from_user.id, m.chat.id)\n", "", 1)

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
