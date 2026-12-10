import io, json, re
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
assert " json" in s and " os" in s and "json.dump" in s
assert s.count("def _save_json(") == 1
i = s.index("def _save_json(")
j = s.find("\ndef ", i)
assert j > i
new_fn = '''def _save_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path) or "data", exist_ok=True)
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except OSError:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    try:
        os.chmod(path, 0o664)
    except Exception:
        pass

'''
s = s[:i] + new_fn + s[j + 1:]

a = '''async def cb_dep_tog(cb: CallbackQuery):
    uid = cb.from_user.id
    _i = int(cb.data.split(":")[3])
    await cb.answer()
    data = _load_json(DEP_PATH)
    lst = [x for x in (data.get(str(uid)) or []) if isinstance(x, dict)]
    if 0 <= _i < len(lst):
        lst[_i]["on"] = 0 if lst[_i].get("on", 1) else 1
        data[str(uid)] = lst
        _save_json(DEP_PATH, data)
    await screen_snipe(cb.bot, uid, cb.message.chat.id)
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''async def cb_dep_tog(cb: CallbackQuery):
    uid = cb.from_user.id
    try:
        _i = int(cb.data.split(":")[3])
    except (IndexError, ValueError):
        await cb.answer("кнопка устарела")
        return
    note = "список обновился"
    data = _load_json(DEP_PATH)
    lst = [x for x in (data.get(str(uid)) or [])
           if isinstance(x, dict) and (x.get("a") or "").strip()]
    if 0 <= _i < len(lst):
        lst[_i]["on"] = 0 if lst[_i].get("on", 1) else 1
        note = "включён" if lst[_i]["on"] else "выключен"
        data[str(uid)] = lst
        try:
            _save_json(DEP_PATH, data)
        except Exception as e:
            note = "не сохранилось: %s" % str(e)[:40]
    await cb.answer(note)
    await screen_snipe(cb.bot, uid, cb.message.chat.id)
'''
s = s.replace(a, b, 1)

c = '''async def cb_dep_del(cb: CallbackQuery):
    uid = cb.from_user.id
    _i = int(cb.data.split(":")[3])
    await cb.answer()
    data = _load_json(DEP_PATH)
    lst = [x for x in (data.get(str(uid)) or []) if isinstance(x, dict)]
    if 0 <= _i < len(lst):
        lst.pop(_i)
        data[str(uid)] = lst
        _save_json(DEP_PATH, data)
    await screen_snipe(cb.bot, uid, cb.message.chat.id)
'''
assert s.count(c) == 1, ("c", s.count(c))
d = '''async def cb_dep_del(cb: CallbackQuery):
    uid = cb.from_user.id
    try:
        _i = int(cb.data.split(":")[3])
    except (IndexError, ValueError):
        await cb.answer("кнопка устарела")
        return
    note = "список обновился"
    data = _load_json(DEP_PATH)
    lst = [x for x in (data.get(str(uid)) or [])
           if isinstance(x, dict) and (x.get("a") or "").strip()]
    if 0 <= _i < len(lst):
        _a = lst.pop(_i)
        note = "удалён %s" % short(_a.get("a") or "", 6)
        data[str(uid)] = lst
        try:
            _save_json(DEP_PATH, data)
        except Exception as e:
            note = "не сохранилось: %s" % str(e)[:40]
    await cb.answer(note)
    await screen_snipe(cb.bot, uid, cb.message.chat.id)
'''
s = s.replace(c, d, 1)

e = '"max_tax": int(d.get("max_tax", 0))'
assert s.count(e) == 1, ("e", s.count(e))
s = s.replace(e, '"max_tax": int(d.get("max_tax", 500))', 1)

f = r'''            f"{DIV}\n{em('bolt','⚡️')} <b>Комиссии кривой — не наши</b>\n<i>Токены с налогом на выход отсекаются фильтром — берём только контракты без побора. Контракт берёт лишь газ: 0.05 TON на покупку и 0.06 TON на продажу. </i>\n<i>По деньгам круг стоит около 0.11 TON: чтобы выйти в ноль, на входе 0.5 TON нужен рост 22%, на 1 TON — 11%, на 2 TON — 5.5%.</i>\n{DIV}\nстатус: <b>{'включено' if c['on'] else 'выключено'}</b>\n"'''
assert s.count(f) == 1, ("f", s.count(f))
g = r'''            f"{DIV}\n{em('bolt','⚡️')} <b>Комиссии кривой — не наши</b>\n"
            "<i>Токены с налогом на выход отсекаются фильтром — берём только контракты без побора.</i>\n"
            "<i>Газ забирает сеть, не мы: 0.05 TON на вход и 0.06 TON на выход, круг 0.11 TON.</i>\n"
            "<i>На 0.005 TON круг стоит 22 входа, на 0.05 — 2.2 входа, на 0.5 — 22%, на 1 — 11%, на 2 — 5.5%.</i>\n"
            + ("<i>0.005 — только на самом старте, пока идёт вертикаль.</i>\n"
               if c["mode"] == "fix" and c["amount"] < 50_000_000 else "")
            + f"{DIV}\nстатус: <b>{'включено' if c['on'] else 'выключено'}</b>\n"'''
s = s.replace(f, g, 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "services/engines.py"
s2 = io.open(p2, encoding="utf-8").read()
h = '            active = {int(k): v for k, v in data.items() if v.get("on")}\n'
assert s2.count(h) == 1, ("h", s2.count(h))
s2 = s2.replace(h, '''            active = {}
            for _k, _v in (data or {}).items():
                try:
                    _kk = int(_k)
                except Exception:
                    continue
                if isinstance(_v, dict) and _v.get("on"):
                    active[_kk] = _v
''', 1)
k = '"max_tax": int(_u0.get("max_tax") or 0),'
assert s2.count(k) == 1, ("k", s2.count(k))
s2 = s2.replace(k, '"max_tax": int(_u0.get("max_tax", 500)),', 1)
m = '''                        if jobs:
                            bought.add(mint)
'''
assert s2.count(m) == 1, ("m", s2.count(m))
s2 = s2.replace(m, '''                        if jobs:
                            bought.add(mint)
                            if len(bought) > 3000:
                                bought.clear()
''', 1)
io.open(p2, "w", encoding="utf-8").write(s2)

p3 = "services/i18n.py"
s3 = io.open(p3, encoding="utf-8").read()
mm = re.search(r"_EXTRA\s*=\s*\{", s3)
assert mm
add = ""
for w, en, zh, es, tr in [
    ("забирает", "takes", "拿走", "se lleva", "alir"),
    ("сеть", "network", "网络", "red", "ag"),
    ("вход", "entry", "入场", "entrada", "giris"),
    ("выход", "exit", "出场", "salida", "cikis"),
    ("входа", "entries", "入场数", "entradas", "giris"),
    ("круг", "round trip", "往返", "ida y vuelta", "gidis donus"),
    ("самом", "the very", "最", "el mismisimo", "en"),
    ("старте", "start", "开始", "inicio", "baslangic"),
    ("пока", "while", "当", "mientras", "surece"),
    ("идёт", "goes", "正在走", "va", "gidiyor"),
    ("вертикаль", "vertical", "竖线", "vertical", "dikey"),
]:
    if '"%s":' % w in s3:
        continue
    add += '    "%s": {"en": "%s", "zh": "%s", "es": "%s", "tr": "%s"},\n' % (w, en, zh, es, tr)
if add:
    s3 = s3[:mm.end()] + "\n" + add + s3[mm.end():]
io.open(p3, "w", encoding="utf-8").write(s3)

dj = "data/snipe.json"
dd = json.load(io.open(dj, encoding="utf-8"))
for v in dd.values():
    if int(v.get("max_tax", 0)) == 0:
        v["max_tax"] = 500
json.dump(dd, io.open(dj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
