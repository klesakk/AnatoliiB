from pathlib import Path

p = Path("services/engines.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''def _mark_bought(mint: str) -> None:
    _RECENT[mint] = time.time()''',
    '''def _mark_bought(mint: str) -> None:
    _RECENT[mint] = time.time()


_NTF: dict = {}


def _ntf_ok(key: str, ttl: float) -> bool:
    now = time.time()
    if len(_NTF) > 2000:
        for _k in [k for k, v in _NTF.items() if v < now - 3600]:
            _NTF.pop(_k, None)
    t = _NTF.get(key)
    if t and now - t < ttl:
        return False
    _NTF[key] = now
    return True''', "ntf")

sub('''    if res[0] == "nowallet":
        await _say(bot, uid, _fail(tag, "\u043d\u0435\u0442 TON-\u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0430",
                                   "\u043a\u043e\u0448\u0435\u043b\u0451\u043a \u043d\u0435 \u043f\u043e\u0434\u043a\u043b\u044e\u0447\u0451\u043d",
                                   "\u0437\u0430\u0432\u0435\u0434\u0438 \u043a\u043e\u0448\u0435\u043b\u0451\u043a \u0432 \u0440\u0430\u0437\u0434\u0435\u043b\u0435 \u00ab\u041c\u043e\u0438 \u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0438\u00bb"),
                   _one_kb("\u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0438", "m:wal"))
        return
    if res[0] == "low":
        await _say(bot, uid, _fail(tag, "\u043c\u0430\u043b\u043e TON",
                                   f"\u043d\u0430 \u0431\u0430\u043b\u0430\u043d\u0441\u0435 {res[1]:.4f}, \u043d\u0443\u0436\u043d\u043e {int(nano) / NANO:g} + \u0433\u0430\u0437",
                                   "\u043f\u043e\u043f\u043e\u043b\u043d\u0438 \u043a\u043e\u0448\u0435\u043b\u0451\u043a \u0438 \u0432\u043a\u043b\u044e\u0447\u0438 \u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435 \u0437\u0430\u043d\u043e\u0432\u043e"),
                   _one_kb("\u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0438", "m:wal"))
        return
    if res[0] == "limit":
        await _say(bot, uid, _fail(tag, "\u043b\u0438\u043c\u0438\u0442 \u043d\u0435 \u043f\u0443\u0441\u043a\u0430\u0435\u0442", res[1],
                                   "\u043f\u043e\u0434\u043d\u0438\u043c\u0438 \u0434\u043d\u0435\u0432\u043d\u043e\u0439 \u043b\u0438\u043c\u0438\u0442 \u0432 \u0440\u0430\u0437\u0434\u0435\u043b\u0435 \u00ab\u041b\u0438\u043c\u0438\u0442\u044b\u00bb"),
                   _one_kb("\u043b\u0438\u043c\u0438\u0442\u044b", "m:lim"))
        return''',
    '''    if res[0] == "nowallet":
        if _ntf_ok("%d:nw" % uid, 3600):
            await _say(bot, uid, _fail(tag, "\u043d\u0435\u0442 TON-\u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0430",
                                       "\u043a\u043e\u0448\u0435\u043b\u0451\u043a \u043d\u0435 \u043f\u043e\u0434\u043a\u043b\u044e\u0447\u0451\u043d",
                                       "\u0437\u0430\u0432\u0435\u0434\u0438 \u043a\u043e\u0448\u0435\u043b\u0451\u043a \u0432 \u0440\u0430\u0437\u0434\u0435\u043b\u0435 \u00ab\u041c\u043e\u0438 \u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0438\u00bb"),
                       _one_kb("\u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0438", "m:wal"))
        return
    if res[0] == "low":
        if _ntf_ok("%d:low" % uid, 1200):
            await _say(bot, uid, _fail(tag, "\u043c\u0430\u043b\u043e TON",
                                       f"\u043d\u0430 \u0431\u0430\u043b\u0430\u043d\u0441\u0435 {res[1]:.4f}, \u043d\u0443\u0436\u043d\u043e {int(nano) / NANO:g} + \u0433\u0430\u0437",
                                       "\u043f\u043e\u043f\u043e\u043b\u043d\u0438 \u043a\u043e\u0448\u0435\u043b\u0451\u043a \u0438 \u0432\u043a\u043b\u044e\u0447\u0438 \u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435 \u0437\u0430\u043d\u043e\u0432\u043e"),
                       _one_kb("\u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0438", "m:wal"))
        return
    if res[0] == "limit":
        if _ntf_ok("%d:lim" % uid, 900):
            await _say(bot, uid, _fail(tag, "\u043b\u0438\u043c\u0438\u0442 \u043d\u0435 \u043f\u0443\u0441\u043a\u0430\u0435\u0442", res[1],
                                       "\u043f\u043e\u0434\u043d\u0438\u043c\u0438 \u0434\u043d\u0435\u0432\u043d\u043e\u0439 \u043b\u0438\u043c\u0438\u0442 \u0432 \u0440\u0430\u0437\u0434\u0435\u043b\u0435 \u00ab\u041b\u0438\u043c\u0438\u0442\u044b\u00bb"),
                       _one_kb("\u043b\u0438\u043c\u0438\u0442\u044b", "m:lim"))
        return''', "guards")

p.write_text(s, encoding="utf-8")
print("ok")
