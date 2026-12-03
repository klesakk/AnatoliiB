p = "tg.py"
s = open(p, encoding="utf-8").read()

s = s.replace("MID: dict[int, int] = {}", "MID: dict[int, int] = {}\nMTYPE: dict[int, str] = {}", 1)

i = s.find("async def render(")
j = s.find("def is_admin(")
assert i > 0 and j > i
s = s[:i] + r'''async def render(bot: Bot, chat_id: int, uid: int, text: str, kb=None,
                 preview=None, photo: bool = False):
    mid = MID.get(uid)
    cur = MTYPE.get(uid)
    want = "photo" if (photo and os.path.exists(BANNER) and len(text) <= 1000) else "text"
    body = text
    lp = LinkPreviewOptions(url=preview, prefer_large_media=True) if preview else None

    for attempt in (0, 1):
        if mid and cur == want:
            try:
                if want == "photo":
                    await bot.edit_message_caption(chat_id=chat_id, message_id=mid,
                                                   caption=body, reply_markup=kb)
                else:
                    await bot.edit_message_text(chat_id=chat_id, message_id=mid, text=body,
                                                reply_markup=kb, link_preview_options=lp)
                return
            except TelegramBadRequest as e:
                low = str(e).lower()
                if "not modified" in low:
                    return
                if "emoji" in low or "entit" in low:
                    body = strip_emoji(text)
                    continue
                mid = None

        if mid and cur != want:
            try:
                await bot.delete_message(chat_id, mid)
            except Exception:
                pass
            mid = None

        if want == "photo":
            m = await bot.send_photo(chat_id, FSInputFile(BANNER), caption=body, reply_markup=kb)
        else:
            m = await bot.send_message(chat_id, body, reply_markup=kb, link_preview_options=lp)
        MID[uid] = m.message_id
        MTYPE[uid] = want
        return

''' + s[j:]

s = s.replace("kb_main(False))", "kb_main(False), photo=True)", 1)
s = s.replace("kb_main(True))", "kb_main(True), photo=True)", 1)

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
