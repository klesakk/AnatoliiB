from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = '                "chg24": _f((at.get("price_change_percentage") or {}).get("h24")),\n'
b = ('                "chg24": _f((at.get("price_change_percentage") or {}).get("h24")),\n'
     '                "chg1": _f((at.get("price_change_percentage") or {}).get("h1")),\n'
     '                "chg6": _f((at.get("price_change_percentage") or {}).get("h6")),\n')
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")

p2 = Path("tg.py")
t = p2.read_text(encoding="utf-8")
old = '''    buttons = []
    for r in rows:
        sign = "+" if r["chg24"] >= 0 else ""
        label = f"{r['symbol']} \u00b7 {TI.compact(r['liq'])} \u00b7 {sign}{r['chg24']:.0f}%"
        buttons.append([Btn(short(label, 34), f"res:{r['mint']}", "coin", "primary")])
    buttons.append([Btn("\u041c\u0435\u043d\u044e", "m:main", "home")])
    await render(m.bot, chat_id, uid,
                 f"{em('bolt', '\u26a1\ufe0f')} <b>\u041f\u043e\u0438\u0441\u043a</b> \u00b7 {len(rows)}\\n{DIV}\\n"
                 "<i>\u043e\u0442\u0441\u043e\u0440\u0442\u0438\u0440\u043e\u0432\u0430\u043d\u043e \u043f\u043e \u043b\u0438\u043a\u0432\u0438\u0434\u043d\u043e\u0441\u0442\u0438</i>",
                 InlineKeyboardMarkup(inline_keyboard=buttons))'''
new = '''    for r in rows[:6]:
        pr = r.get("pair") or {}
        addr = ((pr.get("attributes") or {}).get("address") or pr.get("pairAddress") or "")
        ch = r.get("chain") or "ton"
        url = (f"https://dexscreener.com/{ch}/{addr}" if addr
               else f"https://dexscreener.com/search?q={r['mint']}")
        s1 = r.get("chg1") or 0.0
        s6 = r.get("chg6") or 0.0
        s24 = r.get("chg24") or 0.0
        txt = (f"{em('logo', '\U0001f48e')} <b>{esc(r['symbol'])}</b> \u00b7 {esc(r['name'])}\\n"
               f"\U0001f4a7 LP <b>${TI.compact(r['liq'])}</b> \u00b7 FDV <b>${TI.compact(r['fdv'])}</b>\\n"
               f"\U0001f4ca 1\u0447 {s1:+.1f}% \u00b7 6\u0447 {s6:+.1f}% \u00b7 24\u0447 {s24:+.1f}%\\n"
               f"\U0001f4b0 <b>{r['price']}$</b>")
        kb1 = InlineKeyboardMarkup(inline_keyboard=[[
            Btn("\u041e\u0442\u043a\u0440\u044b\u0442\u044c", f"res:{r['mint']}", "coin", "primary"),
            Btn("\u0413\u0440\u0430\u0444\u0438\u043a", None, "chart", "primary", url)]])
        try:
            await m.bot.send_message(
                chat_id, txt, reply_markup=kb1, parse_mode="HTML",
                link_preview_options=LinkPreviewOptions(url=url, prefer_small_media=True,
                                                        show_above_text=True))
        except Exception:
            pass
    await render(m.bot, chat_id, uid,
                 f"{em('bolt', '\u26a1\ufe0f')} <b>\u041d\u0430\u0439\u0434\u0435\u043d\u043e</b> \u00b7 {len(rows)}\\n{DIV}\\n"
                 "<i>\u043e\u0442\u0441\u043e\u0440\u0442\u0438\u0440\u043e\u0432\u0430\u043d\u043e \u043f\u043e \u043b\u0438\u043a\u0432\u0438\u0434\u043d\u043e\u0441\u0442\u0438</i>",
                 InlineKeyboardMarkup(inline_keyboard=[[Btn("\u041c\u0435\u043d\u044e", "m:main", "home")]]))'''
assert t.count(old) == 1, t.count(old)
p2.write_text(t.replace(old, new), encoding="utf-8")
print("written")
