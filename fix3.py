p = "tg.py"
L = open(p, encoding="utf-8").read().split("\n")

def idx(sub, start=0):
    for k in range(start, len(L)):
        if sub in L[k]:
            return k
    raise SystemExit("не найдено: " + sub)

i = idx("def Btn(")
j = idx("async def render(", i)
L[i:j] = [
    'def Btn(text, data=None, icon=None, style=None, url=None):',
    '    base = {"text": text}',
    '    if url:',
    '        base["url"] = url',
    '    else:',
    '        base["callback_data"] = data',
    '    full = dict(base)',
    '    if icon:',
    '        full["icon_custom_emoji_id"] = EMOJI.get(icon) or None',
    '    if style:',
    '        full["style"] = style',
    '    for kw in (full, base):',
    '        try:',
    '            return InlineKeyboardButton(**kw)',
    '        except TypeError:',
    '            continue',
    '    return InlineKeyboardButton(text=text, callback_data=data or "-")',
    '',
]

L[:] = [l for l in L if 'Btn("Открыть терминал"' not in l]

k = idx("import services.trading as T")
L.insert(k + 1, "import services.engines as engines")

m = idx("asyncio.create_task(monitor(bot))")
L.insert(m + 1, "    asyncio.create_task(engines.snipe_loop(bot, cfg, SLIP))")
L.insert(m + 2, "    asyncio.create_task(engines.copy_loop(bot, cfg, SLIP))")

open(p, "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("готово")
