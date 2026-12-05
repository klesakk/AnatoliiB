import pathlib

# ---------- tg.py: модель и экран ----------
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''def copy_cfg(uid: int) -> dict:
    d = _load_json(COPY_PATH).get(str(uid)) or {}
    return {"target": d.get("target") or "", "pct": int(d.get("pct", 5))}'''
assert s.count(old) == 1, "copy_cfg"
s = s.replace(old, '''def copy_items(uid: int) -> list[dict]:
    d = _load_json(COPY_PATH).get(str(uid)) or {}
    out = []
    for it in (d.get("items") or []):
        t = (it.get("t") or "").strip()
        if t:
            out.append({"t": t, "on": 1 if it.get("on", 1) else 0})
    if not out and (d.get("target") or "").strip():
        out.append({"t": d["target"].strip(), "on": 1})
    return out


def copy_cfg(uid: int) -> dict:
    d = _load_json(COPY_PATH).get(str(uid)) or {}
    items = copy_items(uid)
    act = [x["t"] for x in items if x["on"]]
    return {"target": (act[0] if act else (items[0]["t"] if items else "")),
            "pct": int(d.get("pct", 5)), "items": items}''')

old = '''    cfgc = copy_cfg(uid)
    target = cfgc["target"]
    text = (f"{em('star','⭐️')} <b>Копитрейдинг</b>\\n{DIV}\\n"
            + (f"{note}\\n{DIV}\\n" if note else "")
            + "<i>Бот повторяет покупки выбранного кошелька своим размером.</i>\\n"
            f"{DIV}\\n"
            f"источник: {f'<code>{short(target, 6)}</code>' if target else '<i>не задан</i>'}\\n"
            f"размер копии: <b>{cfgc['pct']}%</b> от свободного баланса\\n"
            f"статус: <b>{'включено' if target else 'выключено'}</b>")
    rows = [[Btn("Указать кошелёк", "copy:set", "wal", "success")],
            [Btn(f"{p}%", f"copy:p:{p}", "coin") for p in (2, 5, 10)],
            [Btn("Свой %", "copy:p:custom", "set", "primary")],
            [Btn("Выключить", "copy:off", "cross", "danger")],
            [Btn("Меню", "m:main", "home", "primary")]]'''
assert s.count(old) == 1, "screen_copy"
s = s.replace(old, '''    cfgc = copy_cfg(uid)
    items = cfgc["items"]
    act = sum(1 for x in items if x["on"])
    text = (f"{em('star','⭐️')} <b>Копитрейдинг</b>\\n{DIV}\\n"
            + (f"{note}\\n{DIV}\\n" if note else "")
            + "<i>Бот повторяет покупки кошельков-источников своим размером.</i>\\n"
            f"{DIV}\\n")
    if items:
        for i, it in enumerate(items, 1):
            text += f"{i}. {'🟢' if it['on'] else '⚪️'} <code>{short(it['t'], 6)}</code>\\n"
        text += f"{DIV}\\nисточников: <b>{act}</b> из {len(items)}\\n"
    else:
        text += "источники: <i>не заданы</i>\\n"
    text += (f"размер копии: <b>{cfgc['pct']}%</b> от свободного баланса\\n"
             f"статус: <b>{'включено' if act else 'выключено'}</b>")
    rows = [[Btn("Добавить кошелёк", "copy:set", "wal", "success")]]
    for i, it in enumerate(items):
        rows.append([Btn(("🟢 " if it["on"] else "⚪️ ") + short(it["t"], 5),
                         f"copy:t:{i}", "check" if it["on"] else "cross",
                         "success" if it["on"] else "primary"),
                     Btn("✕", f"copy:d:{i}", "cross", "danger")])
    rows.append([Btn(f"{p}%", f"copy:p:{p}", "coin") for p in (2, 5, 10)])
    rows.append([Btn("Свой %", "copy:p:custom", "set", "primary")])
    if act:
        rows.append([Btn("Выключить всё", "copy:off", "cross", "danger")])
    rows.append([Btn("Меню", "m:main", "home", "primary")])''')

# добавление источника — в список, без перезаписи
old = '''    data = _load_json(COPY_PATH)
    data[str(uid)] = {**copy_cfg(uid), "target": addr}
    _save_json(COPY_PATH, data)
    await state.clear()
    await screen_copy(m.bot, uid, chat_id, f"{em('check', '✅')} источник сохранён")'''
assert s.count(old) == 1, "add target"
s = s.replace(old, '''    items = copy_items(uid)
    if any(x["t"] == addr for x in items):
        note = "этот кошелёк уже в списке"
    else:
        items.append({"t": addr, "on": 1})
        note = "источник добавлен"
    data = _load_json(COPY_PATH)
    d = data.get(str(uid)) or {}
    d["items"] = items
    d["target"] = ""
    data[str(uid)] = d
    _save_json(COPY_PATH, data)
    await state.clear()
    await screen_copy(m.bot, uid, chat_id, f"{em('check', '✅')} {note}")''')

# процент — без затирания списка
old = '''    data = _load_json(COPY_PATH)
    data[str(uid)] = {**copy_cfg(uid), "pct": pct}
    _save_json(COPY_PATH, data)'''
assert s.count(old) == 1, "pct msg"
s = s.replace(old, '''    data = _load_json(COPY_PATH)
    d = data.get(str(uid)) or {}
    d["pct"] = pct
    data[str(uid)] = d
    _save_json(COPY_PATH, data)''')

old = '''    data = _load_json(COPY_PATH)
    data[str(cb.from_user.id)] = {**copy_cfg(cb.from_user.id), "pct": pct}
    _save_json(COPY_PATH, data)'''
assert s.count(old) == 1, "pct cb"
s = s.replace(old, '''    data = _load_json(COPY_PATH)
    d = data.get(str(cb.from_user.id)) or {}
    d["pct"] = pct
    data[str(cb.from_user.id)] = d
    _save_json(COPY_PATH, data)''')

# выключить всё
old = '''    data = _load_json(COPY_PATH)
    data[str(cb.from_user.id)] = {**copy_cfg(cb.from_user.id), "target": ""}
    _save_json(COPY_PATH, data)
    await cb.answer("выключено")'''
assert s.count(old) == 1, "off"
s = s.replace(old, '''    uid = cb.from_user.id
    data = _load_json(COPY_PATH)
    d = data.get(str(uid)) or {}
    d["items"] = [{"t": x["t"], "on": 0} for x in copy_items(uid)]
    d["target"] = ""
    data[str(uid)] = d
    _save_json(COPY_PATH, data)
    await cb.answer("выключено")''')

# новые обработчики: тумблер и удаление источника
old = '''@dp.callback_query(F.data.startswith("copy:p:"))'''
assert s.count(old) == 1, "pct handler anchor"
s = s.replace(old, '''@dp.callback_query(F.data.startswith("copy:t:"))
async def cb_copy_toggle(cb: CallbackQuery):
    uid = cb.from_user.id
    i = int(cb.data.split(":")[2])
    items = copy_items(uid)
    on = 0
    if i < len(items):
        items[i]["on"] = 0 if items[i]["on"] else 1
        on = items[i]["on"]
        data = _load_json(COPY_PATH)
        d = data.get(str(uid)) or {}
        d["items"] = items
        d["target"] = ""
        data[str(uid)] = d
        _save_json(COPY_PATH, data)
    await cb.answer("включено" if on else "выключено")
    await screen_copy(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.startswith("copy:d:"))
async def cb_copy_del(cb: CallbackQuery):
    uid = cb.from_user.id
    i = int(cb.data.split(":")[2])
    items = copy_items(uid)
    if i < len(items):
        items.pop(i)
        data = _load_json(COPY_PATH)
        d = data.get(str(uid)) or {}
        d["items"] = items
        d["target"] = ""
        data[str(uid)] = d
        _save_json(COPY_PATH, data)
    await cb.answer("удалено")
    await screen_copy(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.startswith("copy:p:"))''')

P.write_text(s, encoding="utf-8")
print("tg patched")

# ---------- engines.py: обход списка, курсор по паре ----------
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

old = 'def _cur_put(uid: int, target: str, cur: dict, seen: set) -> None:'
assert s.count(old) == 1, "cur_put"
s = s.replace(old, 'def _cur_put(key: str, target: str, cur: dict, seen: set) -> None:')
old = '        d[str(uid)] = {"target": target, "lt": int(cur.get("lt") or 0),'
assert s.count(old) == 1, "cur_put body"
s = s.replace(old, '        d[key] = {"target": target, "lt": int(cur.get("lt") or 0),')

old = '''async def copy_loop(bot, cfg, slip: int):'''
assert s.count(old) == 1, "copy_loop"
s = s.replace(old, '''def _copy_items(v: dict) -> list[dict]:
    out = []
    for it in (v.get("items") or []):
        t = (it.get("t") or "").strip()
        if t:
            out.append({"t": t, "on": 1 if it.get("on", 1) else 0})
    if not out and (v.get("target") or "").strip():
        out.append({"t": v["target"].strip(), "on": 1})
    return out


async def copy_loop(bot, cfg, slip: int):''')

old = '''            for k, v in list(data.items()):
                target = (v.get("target") or "").strip()
                if not target:
                    continue
                uid = int(k)
                saved = await asyncio.to_thread(_cur_all)
                st = saved.get(str(uid)) or {}
                if (st.get("target") or "") != target:
                    st = {}
                cur = {"lt": int(st.get("lt") or 0)}
                seen = set(st.get("seen") or [])
                first = not seen and not cur["lt"]
                mints = await _ton_buys(target, seen, cur)
                await asyncio.to_thread(_cur_put, uid, target, cur, seen)
                print("copy", target[:8], len(mints), flush=True)
                if first:
                    await _say(bot, uid, ("👀 слежу за <code>%s…</code>" + chr(10)
                                          + "<i>в истории %d покупок, жду следующую</i>")
                               % (target[:8], len(mints)))
                    continue
                if not mints:
                    continue
                pct = max(1, int(v.get("pct", 5)))'''
assert s.count(old) == 1, "loop head"
s = s.replace(old, '''            for k, v in list(data.items()):
                uid = int(k)
                pct = max(1, int(v.get("pct", 5)))
                for it in _copy_items(v):
                    if not it["on"]:
                        continue
                    target = it["t"]
                    key = "%d:%s" % (uid, target)
                    saved = await asyncio.to_thread(_cur_all)
                    st = saved.get(key) or {}
                    if not st:
                        old = saved.get(str(uid)) or {}
                        if (old.get("target") or "") == target:
                            st = old
                    cur = {"lt": int(st.get("lt") or 0)}
                    seen = set(st.get("seen") or [])
                    first = not seen and not cur["lt"]
                    mints = await _ton_buys(target, seen, cur)
                    await asyncio.to_thread(_cur_put, key, target, cur, seen)
                    print("copy", target[:8], len(mints), flush=True)
                    if first:
                        await _say(bot, uid, ("👀 слежу за <code>%s…</code>" + chr(10)
                                              + "<i>в истории %d покупок, жду следующую</i>")
                                   % (target[:8], len(mints)))
                        continue
                    if not mints:
                        continue''')

P.write_text(s, encoding="utf-8")
print("engines patched")
