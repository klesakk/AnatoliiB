from pathlib import Path

p = Path("services/engines.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''    title = "Копия не исполнена" if tag == "копия" else "Снайп не исполнен"''',
    '''    title = ("\u0421\u043d\u0430\u0439\u043f \u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440\u0430 \u043d\u0435 \u0438\u0441\u043f\u043e\u043b\u043d\u0435\u043d"
             if tag == "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440"
             else ("\u041a\u043e\u043f\u0438\u044f \u043d\u0435 \u0438\u0441\u043f\u043e\u043b\u043d\u0435\u043d\u0430"
                   if tag == "\u043a\u043e\u043f\u0438\u044f"
                   else "\u0421\u043d\u0430\u0439\u043f \u043d\u0435 \u0438\u0441\u043f\u043e\u043b\u043d\u0435\u043d"))''',
    "fail title")

sub('''def _hit_text(tag: str, mint: str, amt: int, info: dict, sig: str) -> str:''',
    '''def _hit_text(tag: str, mint: str, amt: int, info: dict, sig: str,
              src: str = "") -> str:''',
    "hit sig")

sub('''    head = "\U0001F3AF <b>\u0441\u043d\u0430\u0439\u043f</b>" if tag == "\u0441\u043d\u0430\u0439\u043f" else "\U0001F4E1 <b>\u043a\u043e\u043f\u0438\u044f \u0441\u0434\u0435\u043b\u043a\u0438</b>"''',
    '''    if tag == "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440":
        head = "\U0001F680 <b>\u0421\u041d\u0410\u0419\u041f \u0414\u0415\u041f\u041b\u041e\u0419\u0415\u0420\u0410</b>"
    elif tag == "\u0441\u043d\u0430\u0439\u043f":
        head = "\U0001F3AF <b>\u0441\u043d\u0430\u0439\u043f</b>"
    else:
        head = "\U0001F4E1 <b>\u043a\u043e\u043f\u0438\u044f \u0441\u0434\u0435\u043b\u043a\u0438</b>"''',
    "hit head")

sub('''           f"<code>{mint}</code>", DIVS]''',
    '''           f"<code>{mint}</code>", DIVS]
    if tag == "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440" and src:
        out.append("\U0001F464 <b>\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440</b> "
                   "<a href=\\"https://tonviewer.com/%s\\"><code>%s\\u2026%s</code></a>"
                   % (src, src[:12], src[-4:]))
        out.append(DIVS)''',
    "hit dep line")

sub('''    out.append("<i>\u0441\u0434\u0435\u043b\u043a\u0430 \u0446\u0435\u043b\u0435\u0432\u043e\u0433\u043e \u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0430 \u043f\u043e\u0432\u0442\u043e\u0440\u0435\u043d\u0430</i>" if tag == "\u043a\u043e\u043f\u0438\u044f"
               else "<i>\u0441\u0432\u0435\u0436\u0438\u0439 \u043f\u0443\u043b, \u0441\u043b\u0435\u0434\u0438 \u0437\u0430 \u0446\u0435\u043d\u043e\u0439</i>")''',
    '''    if tag == "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440":
        out.append("<i>\u043c\u0438\u043d\u0442 \u043e\u0442 \u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0430-\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440\u0430, \u0432\u0445\u043e\u0434 \u043f\u043e \u0441\u0438\u0433\u043d\u0430\u043b\u0443</i>")
    elif tag == "\u043a\u043e\u043f\u0438\u044f":
        out.append("<i>\u0441\u0434\u0435\u043b\u043a\u0430 \u0446\u0435\u043b\u0435\u0432\u043e\u0433\u043e \u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0430 \u043f\u043e\u0432\u0442\u043e\u0440\u0435\u043d\u0430</i>")
    else:
        out.append("<i>\u0441\u0432\u0435\u0436\u0438\u0439 \u043f\u0443\u043b, \u0441\u043b\u0435\u0434\u0438 \u0437\u0430 \u0446\u0435\u043d\u043e\u0439</i>")''',
    "hit footer")

sub('''    await _say(bot, uid, _hit_text(tag, mint, amt, info, sig), _hit_kb(mint, pid))''',
    '''    await _say(bot, uid, _hit_text(tag, mint, amt, info, sig, src), _hit_kb(mint, pid))''',
    "hit call")

sub('''HOT: dict[str, float] = {}
HOTS: dict[str, float] = {}''',
    '''HOT: dict[str, float] = {}
HOTS: dict[str, float] = {}
HOTD: dict[str, str] = {}''',
    "hotd decl")

sub('''                            HOTS[mnt] = _ts
                            HOT[mnt] = time.time() + 240''',
    '''                            HOTS[mnt] = _ts
                            HOTD[mnt] = a
                            HOT[mnt] = time.time() + 240''',
    "hotd set")

sub('''            for _k in [k for k, v in HOT.items() if v < _n - 600]:
                HOT.pop(_k, None)''',
    '''            for _k in [k for k, v in HOT.items() if v < _n - 600]:
                HOT.pop(_k, None)
                HOTD.pop(_k, None)''',
    "hotd clean")

sub('''                            jobs.append(_guarded(bot, cfg, uid, mint, _amt,
                                                 "\u0441\u043d\u0430\u0439\u043f", liq, p.get("dex", "")))''',
    '''                            _dep = HOTD.get(mint) or ""
                            jobs.append(_guarded(bot, cfg, uid, mint, _amt,
                                                 "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440" if _dep else "\u0441\u043d\u0430\u0439\u043f",
                                                 liq, p.get("dex", ""), _dep))''',
    "jobs tag")

p.write_text(s, encoding="utf-8")
print("ok")
