import pathlib
p = pathlib.Path("tg.py"); L = p.read_text(encoding="utf-8").split("\n")
i0 = next(i for i, l in enumerate(L) if l.startswith("async def sell_list("))
L[i0] = L[i0].replace("wid: int | None = None):",
                      "wid: int | None = None, page: int = 0):")
i1 = next(i for i in range(i0, len(L)) if "rpc = solana_client.connect(cfg.rpc_url)" in L[i])
L[i1:i1] = [
    "    _per = 8",
    "    _pages = max(1, (len(rows) + _per - 1) // _per)",
    "    page = max(0, min(page, _pages - 1))",
    "    rows = rows[page * _per:(page + 1) * _per]",
]
i2 = next(i for i in range(i0, len(L)) if '_b.append([Btn("Меню", "m:main", "home", "primary")])' in L[i])
L[i2:i2] = [
    "        if _pages > 1:",
    "            _nav = []",
    "            if page > 0:",
    '                _nav.append(Btn("◀", "sellpg:%d:%d" % (page - 1, wid or 0), None, "primary"))',
    '            _nav.append(Btn("%d/%d" % (page + 1, _pages), "sellpg:%d:%d" % (page, wid or 0), None, "primary"))',
    "            if page < _pages - 1:",
    '                _nav.append(Btn("▶", "sellpg:%d:%d" % (page + 1, wid or 0), None, "primary"))',
    "            _b.append(_nav)",
]
i3 = next(i for i, l in enumerate(L) if "await sell_list(cb.bot, cb.from_user.id, cb.message.chat.id, int(cb.data[3:]))" in l)
L[i3 + 1:i3 + 1] = [
    "",
    '@dp.callback_query(F.data.startswith("sellpg:"))',
    "async def cb_sellpg(cb: CallbackQuery):",
    "    try:",
    "        await cb.answer()",
    "    except Exception:",
    "        pass",
    "    try:",
    '        _, _p, _w = cb.data.split(":")',
    "        _pg = int(_p)",
    "        _wid = int(_w) or None",
    "    except Exception:",
    "        _pg, _wid = 0, None",
    "    await sell_list(cb.bot, cb.from_user.id, cb.message.chat.id, _wid, _pg)",
]
p.write_text("\n".join(L), encoding="utf-8")
print("ok")
