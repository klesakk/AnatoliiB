import pathlib

ip = pathlib.Path("services/i18n.py"); s = ip.read_text(encoding="utf-8")
if '_EXTRA.setdefault("часов", "hours")' in s:
    s = s.replace('_EXTRA.setdefault("часов", "hours")', '_EXTRA["часов"] = {"ru": "часов", "en": "hours"}', 1)
if '_EXTRA["часов"]' not in s:
    s = s.rstrip("\n") + '\n\n_EXTRA["часов"] = {"ru": "часов", "en": "hours"}\n'
a = '    text = _EXTRA_PAT.sub(lambda m: (_EXTRA.get(m.group(0).lower()) or {}).get(lang) or m.group(0), text)'
if a in s:
    s = s.replace(a, '''    def _one(m):
        _v = _EXTRA.get(m.group(0).lower())
        _t = _v.get(lang) if isinstance(_v, dict) else (_v or None)
        return _t or m.group(0)
    text = _EXTRA_PAT.sub(_one, text)''', 1)
if "_EXTRA[_k] = {" not in s:
    s = s.rstrip("\n") + '\n\nfor _k in [k for k, v in _EXTRA.items() if isinstance(v, str)]:\n    _EXTRA[_k] = {"ru": _k, "en": _EXTRA[_k]}\n'
ip.write_text(s, encoding="utf-8")
print("i18n ok")

def apply(path, reps, marker):
    p = pathlib.Path(path); s = p.read_text(encoding="utf-8")
    if marker in s:
        print(path, "already"); return
    for a, b, n in reps:
        assert s.count(a) == n, (path, a[:45], s.count(a))
        s = s.replace(a, b, 1)
    p.write_text(s, encoding="utf-8")
    print(path, "patched")

T = []
T.append(('<i>возраст минта до 45 минут · глубина пула не ниже порога · вердикт по ', '<i>возраст минта до 6 часов · глубина пула не ниже порога · вердикт по ', 1))
T.append(('Btn("0.005", "snipe:amt:5000000", "coin")', 'Btn("0.5", "snipe:amt:500000000", "coin")', 1))
T.append(('Btn("0.01", "snipe:amt:10000000", "coin")', 'Btn("1", "snipe:amt:1000000000", "coin")', 1))
T.append(('Btn("0.02", "snipe:amt:20000000", "coin")', 'Btn("2", "snipe:amt:2000000000", "coin")', 1))
T.append(('else "Сколько TON тратить на один снайп? От 0.005 до 5.")', 'else "Сколько TON тратить на один снайп? От 0.5 до 10.")', 1))
T.append(('    if not 0.001 <= val <= 10:', '    if not 0.5 <= val <= 10:', 1))
T.append(('Допустимо от 0.001 до 10 TON.', 'Допустимо от 0.5 до 10 TON.', 1))
T.append(('"amount": int(d.get("amount", 10_000_000)),', '"amount": int(d.get("amount", 500_000_000)),', 2))
T.append(('''            f"статус: <b>{'включено' if c['on'] else 'выключено'}</b>\\n"''', '''            f"{em('bolt','⚡️')} <i>кривая берёт 0.1 TON на вход · налог 10% на выход · ниже 0.5 TON — минус</i>\\n{DIV}\\nстатус: <b>{'включено' if c['on'] else 'выключено'}</b>\\n"''', 1))
T.append(('            "max_open": int(d.get("max_open", 0))}', '            "max_open": int(d.get("max_open", 0)),\n            "max_tax": int(d.get("max_tax", 500))}', 1))
T.append(('''            f"фильтр ликвидности: <b>≥ ${c['min_liq']}</b>\\n"''', '''            f"фильтр ликвидности: <b>≥ ${c['min_liq']}</b>\\n"\n            f"налог на выход: <b>{'≤ ' + str(c['max_tax'] // 100) if c['max_tax'] > 0 else '∞'}%</b>\\n"''', 1))
T.append(('''        rows.append([Btn("0.5", "snipe:amt:500000000", "coin"),
                     Btn("1", "snipe:amt:1000000000", "coin"),
                     Btn("2", "snipe:amt:2000000000", "coin")])''', '''        rows.append([Btn("0.5", "snipe:amt:500000000", "coin"),
                     Btn("1", "snipe:amt:1000000000", "coin"),
                     Btn("2", "snipe:amt:2000000000", "coin")])\n        rows.append([Btn("налог 0%", "snipe:tax:0", "coin"),\n                     Btn("3%", "snipe:tax:300", "coin"),\n                     Btn("5%", "snipe:tax:500", "coin"),\n                     Btn("∞", "snipe:tax:-1", "coin")])''', 1))
T.append(('''@dp.callback_query(F.data.startswith("snipe:amt:"))''', '''@dp.callback_query(F.data.startswith("snipe:tax:"))
async def cb_snipe_tax(cb: CallbackQuery):
    v = int(cb.data.split(":")[2])
    data = _load_json(SNIPE_PATH)
    data[str(cb.from_user.id)] = {**snipe_cfg(cb.from_user.id), "max_tax": v}
    _save_json(SNIPE_PATH, data)
    await cb.answer("∞" if v < 0 else f"≤ {v // 100}%")
    await screen_snipe(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data.startswith("snipe:amt:"))''', 1))
apply("tg.py", T, '"max_tax"')

E = []
E.append(('''                    try:
                        await asyncio.to_thread(TT.bonding_data, mint)
                    except Exception:''', '''                    _tax = 0
                    try:
                        _bd = await asyncio.to_thread(TT.bonding_data, mint)
                        _tax = int(_bd[5]) * 10
                    except Exception:''', 1))
E.append(('''                        for uid, u in active.items():
                            if liq and liq < int(u.get("min_liq", 300)):
                                continue''', '''                        for uid, u in active.items():
                            if liq and liq < int(u.get("min_liq", 300)):
                                continue
                            _mt = int(u.get("max_tax", 500))
                            if _mt > 0 and _tax > _mt:
                                continue''', 1))
E.append(('''                                                 liq, p.get("dex", ""), _dep))''', '''                                                 liq, p.get("dex", ""), _dep, _tax))''', 1))
E.append(('''                        "max_open": int(_u0.get("max_open") or 0),
                        "max_age": int(_u0.get("max_age") or 1800)}''', '''                        "max_open": int(_u0.get("max_open") or 0),
                        "max_tax": int(_u0.get("max_tax") or 500),
                        "max_age": int(_u0.get("max_age") or 1800)}''', 1))
E.append(('''                   liq: float = 0.0, dex: str = "", src: str = "") -> None:''', '''                   liq: float = 0.0, dex: str = "", src: str = "",
                   tax: int = 0) -> None:''', 1))
E.append(('''def _hit_text(tag: str, mint: str, amt: int, info: dict, sig: str,
              src: str = "") -> str:''', '''def _hit_text(tag: str, mint: str, amt: int, info: dict, sig: str,
              src: str = "", tax: int = 0) -> str:''', 1))
E.append(('''    out.append(f"вход <b>{amt / NANO:g} TON</b>")''', '''    out.append(f"вход <b>{amt / NANO:g} TON</b>")
    if tax:
        out.append(f"налог на выход <b>{tax / 100:g}%</b>")''', 1))
E.append(('''_hit_text(tag, mint, amt, info, sig, src), _hit_kb(mint, pid))''', '''_hit_text(tag, mint, amt, info, sig, src, tax), _hit_kb(mint, pid))''', 1))
apply("services/engines.py", E, '"max_tax"')
