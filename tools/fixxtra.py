import pathlib

def sub(path, a, b):
    p = pathlib.Path(path); s = p.read_text(encoding="utf-8")
    assert s.count(a) == 1, (path, a[:50], s.count(a))
    p.write_text(s.replace(a, b, 1), encoding="utf-8")

def apply(path, reps, marker):
    p = pathlib.Path(path); s = p.read_text(encoding="utf-8")
    if marker in s:
        print(path, "already"); return
    for a, b in reps:
        assert s.count(a) == 1, (path, a[:50], s.count(a))
        s = s.replace(a, b, 1)
    p.write_text(s, encoding="utf-8")
    print(path, "patched")

sub("services/i18n.py", '_EXTRA.setdefault("часов", "hours")',
    '_EXTRA["часов"] = {"ru": "часов", "en": "hours"}')

T = []
T.append(('            "max_open": int(d.get("max_open", 0))}', '            "max_open": int(d.get("max_open", 0)),\n            "max_tax": int(d.get("max_tax", 500))}'))
T.append(('''            f"фильтр ликвидности: <b>≥ ${c['min_liq']}</b>\\n"''', '''            f"фильтр ликвидности: <b>≥ ${c['min_liq']}</b>\\n"\n            f"налог на выход: <b>{'≤ ' + str(c['max_tax'] // 100) if c['max_tax'] > 0 else '∞'}%</b>\\n"'''))
T.append(('''        rows.append([Btn("0.5", "snipe:amt:500000000", "coin"),
                     Btn("1", "snipe:amt:1000000000", "coin"),
                     Btn("2", "snipe:amt:2000000000", "coin")])''', '''        rows.append([Btn("0.5", "snipe:amt:500000000", "coin"),
                     Btn("1", "snipe:amt:1000000000", "coin"),
                     Btn("2", "snipe:amt:2000000000", "coin")])\n        rows.append([Btn("налог 0%", "snipe:tax:0", "coin"),\n                     Btn("3%", "snipe:tax:300", "coin"),\n                     Btn("5%", "snipe:tax:500", "coin"),\n                     Btn("∞", "snipe:tax:-1", "coin")])'''))
T.append(('''@dp.callback_query(F.data.startswith("snipe:amt:"))''', '''@dp.callback_query(F.data.startswith("snipe:tax:"))
async def cb_snipe_tax(cb: CallbackQuery):
    v = int(cb.data.split(":")[2])
    data = _load_json(SNIPE_PATH)
    data[str(cb.from_user.id)] = {**snipe_cfg(cb.from_user.id), "max_tax": v}
    _save_json(SNIPE_PATH, data)
    await cb.answer("∞" if v < 0 else f"≤ {v // 100}%")
    await screen_snipe(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data.startswith("snipe:amt:"))'''))
apply("tg.py", T, '"max_tax"')

E = []
E.append(('''                    try:
                        await asyncio.to_thread(TT.bonding_data, mint)
                    except Exception:''', '''                    _tax = 0
                    try:
                        _bd = await asyncio.to_thread(TT.bonding_data, mint)
                        _tax = int(_bd[5]) * 10
                    except Exception:'''))
E.append(('''                        for uid, u in active.items():
                            if liq and liq < int(u.get("min_liq", 300)):
                                continue''', '''                        for uid, u in active.items():
                            if liq and liq < int(u.get("min_liq", 300)):
                                continue
                            _mt = int(u.get("max_tax", 500))
                            if _mt > 0 and _tax > _mt:
                                continue'''))
E.append(('''                                                 liq, p.get("dex", ""), _dep))''', '''                                                 liq, p.get("dex", ""), _dep, _tax))'''))
E.append(('''                        "max_open": int(_u0.get("max_open") or 0),
                        "max_age": int(_u0.get("max_age") or 1800)}''', '''                        "max_open": int(_u0.get("max_open") or 0),
                        "max_tax": int(_u0.get("max_tax") or 500),
                        "max_age": int(_u0.get("max_age") or 1800)}'''))
E.append(('''                   liq: float = 0.0, dex: str = "", src: str = "") -> None:''', '''                   liq: float = 0.0, dex: str = "", src: str = "",
                   tax: int = 0) -> None:'''))
E.append(('''def _hit_text(tag: str, mint: str, amt: int, info: dict, sig: str,
              src: str = "") -> str:''', '''def _hit_text(tag: str, mint: str, amt: int, info: dict, sig: str,
              src: str = "", tax: int = 0) -> str:'''))
E.append(('''    out.append(f"вход <b>{amt / NANO:g} TON</b>")''', '''    out.append(f"вход <b>{amt / NANO:g} TON</b>")
    if tax:
        out.append(f"налог на выход <b>{tax / 100:g}%</b>")'''))
E.append(('''_hit_text(tag, mint, amt, info, sig, src), _hit_kb(mint, pid))''', '''_hit_text(tag, mint, amt, info, sig, src, tax), _hit_kb(mint, pid))'''))
apply("services/engines.py", E, '"max_tax"')
