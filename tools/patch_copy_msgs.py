import pathlib

# 1) send_boc: дубликат — не провал, возвращаем реальный хеш
P = pathlib.Path("services/ton.py")
s = P.read_text(encoding="utf-8")
old = '''            if r.status_code == 429 or r.status_code >= 500:
                raise RuntimeError(f"http {r.status_code}")
            raise TonError(f"{r.status_code}: {r.text[:200]}")'''
assert s.count(old) == 1, "send_boc tail"
s = s.replace(old, '''            if r.status_code == 400 and "duplicate" in r.text.lower():
                import hashlib
                return base64.urlsafe_b64encode(
                    hashlib.sha256(boc).digest()).decode().rstrip("=")
            if r.status_code == 429 or r.status_code >= 500:
                raise RuntimeError(f"http {r.status_code}")
            raise TonError(f"{r.status_code}: {r.text[:200]}")''')
P.write_text(s, encoding="utf-8")

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

# 2) запас на газ в проверке баланса
old = '''            if amt + RESERVE > bal:
                return ("low", bal / NANO)'''
assert s.count(old) == 1, "bal guard"
s = s.replace(old, '''            if amt + max(RESERVE, 250_000_000) > bal:
                return ("low", bal / NANO)''')

# 3) человеческие причины и оформление
old = '''def _fail(tag: str, head: str, why: str) -> str:
    return f"⚠️ <b>{tag} не прошёл</b>\\n{DIVS}\\n{head}\\n<i>{_esc(why)}</i>"'''
assert s.count(old) == 1, "fail fn"
s = s.replace(old, '''def _human(why: str) -> str:
    w = (why or "").lower()
    if "duplicate" in w or "дубликат" in w:
        return "сеть уже приняла это сообщение"
    if "мало ton" in w:
        return "не хватает TON на сделку и газ"
    if "timeout" in w or "таймаут" in w:
        return "нода не ответила вовремя"
    if "пресейл" in w:
        return "не удалось определить контракт кривой"
    if "жетоны не пришли" in w:
        return "токены не пришли, TON вернулся рефандом"
    if "лимит" in w:
        return "сработал дневной лимит"
    if "нет этого токена" in w:
        return "на кошельке нет токена"
    if "маршрут" in w:
        return "пул не даёт маршрут на такой объём"
    return (why or "причина неизвестна")[:110]


def _fail(tag: str, head: str, why: str, hint: str = "") -> str:
    title = "Копия не исполнена" if tag == "копия" else "Снайп не исполнен"
    out = [f"⚠️ <b>{title}</b>", DIVS, f"🔻 <b>{_esc(head)}</b>",
           f"<i>{_esc(_human(why))}</i>"]
    if hint:
        out += [DIVS, f"💡 {_esc(hint)}"]
    return "\\n".join(out)''')

# 4) вызовы с подсказками
old = '''        await _say(bot, uid, _fail(tag, "сделка не прошла", why[:110]),
                   _one_kb("меню", "m:main"))'''
assert s.count(old) == 1, "fail buy"
s = s.replace(old, '''        await _say(bot, uid, _fail(tag, "сделка не прошла", why,
                                   "проверь баланс и повтори"),
                   _one_kb("меню", "m:main"))''')

old = '''        await _say(bot, uid, _fail(tag, "нет TON-кошелька",
                                   "заведи кошелёк в разделе «Мои кошельки»"),
                   _one_kb("кошельки", "m:wal"))'''
assert s.count(old) == 1, "fail nowallet"
s = s.replace(old, '''        await _say(bot, uid, _fail(tag, "нет TON-кошелька",
                                   "кошелёк не подключён",
                                   "заведи кошелёк в разделе «Мои кошельки»"),
                   _one_kb("кошельки", "m:wal"))''')

old = '''        await _say(bot, uid, _fail(tag, "мало TON",
                                   f"на балансе {res[1]:.4f}, нужно {int(nano) / NANO:g} + газ"),
                   _one_kb("кошельки", "m:wal"))'''
assert s.count(old) == 1, "fail low"
s = s.replace(old, '''        await _say(bot, uid, _fail(tag, "мало TON",
                                   f"на балансе {res[1]:.4f}, нужно {int(nano) / NANO:g} + газ",
                                   "пополни кошелёк и включи копирование заново"),
                   _one_kb("кошельки", "m:wal"))''')

old = '''        await _say(bot, uid, _fail(tag, "лимит не пускает", res[1]),
                   _one_kb("лимиты", "m:lim"))'''
assert s.count(old) == 1, "fail limit"
s = s.replace(old, '''        await _say(bot, uid, _fail(tag, "лимит не пускает", res[1],
                                   "подними дневной лимит в разделе «Лимиты»"),
                   _one_kb("лимиты", "m:lim"))''')

P.write_text(s, encoding="utf-8")
print("patched copy msgs")
