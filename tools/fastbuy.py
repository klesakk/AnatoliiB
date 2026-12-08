#!/usr/bin/env python3
"""TON-покупка: своп в ожидаемом пути, ожидание баланса и карточка — в фоне."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
I = pathlib.Path("services/i18n.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

def sub(old, new, tag):
    global src
    if new in src:
        print("уже есть:", tag); return
    n = src.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new, 1)
    print("вставлено:", tag)

sub('r = TT.buy(c, cfg, wid, mint, lamports, slip)',
    'r = TT.buy(c, cfg, wid, mint, lamports, slip, quick=True)',
    "quick")

sub('''                got = int(r.get("filled") or r["out_raw"])
                _w = c.execute("SELECT address FROM wallets WHERE id = ?", (wid,)).fetchone()
                _have = 0
                for _ in range(6):
                    try:
                        _have = TT.token_balance(_w["address"], mint) - _b0
                    except Exception:
                        _have = 0
                    if _have > 0:
                        break
                    time.sleep(2)
                if _have <= 0:
                    c.execute("DELETE FROM positions WHERE id = ? AND status = 'pending'", (_pid,))
                    c.commit()
                    return "ton:" + (r.get("hash") or r["wallet"]), int(r["out_raw"]), None
                try:
                    _dec = int(TT.token_meta(mint).get("decimals") or 9)
                except Exception:
                    _dec = 9
                _ep = Pos.entry_price(int(lamports), _have, _dec)
                if _ex is not None:
                    _oid = int(_ex["id"])
                    _oa = int(_ex["amount_raw"] or 0) + _have
                    _os = int(_ex["spent_lamports"] or 0) + int(lamports)
                    c.execute(
                        "UPDATE positions SET amount_raw = ?, amount_start = ?, spent_lamports = ?,"
                        " spent_start = ?, entry_price = ?, token_decimals = ? WHERE id = ?",
                        (_oa, _oa, _os, _os, Pos.entry_price(_os, _oa, _dec), _dec, _oid))
                    c.execute("DELETE FROM positions WHERE id = ?", (_pid,))
                    c.commit()
                    return "ton:" + (r.get("hash") or r["wallet"]), int(r["out_raw"]), _oid
                c.execute(
                    "UPDATE positions SET amount_raw = ?, amount_start = ?, spent_start = ?,"
                    " entry_price = ?, token_decimals = ?, base_bal = ?, status = 'open'"
                    " WHERE id = ?",
                    (_have, _have, int(lamports), _ep, _dec, _b0, _pid))
                c.commit()
                return "ton:" + (r.get("hash") or r["wallet"]), int(r["out_raw"]), _pid''',
'''                return ("ton:" + (r.get("hash") or r["wallet"]), int(r.get("out_raw") or 0),
                        _pid, _b0, int(_ex["id"]) if _ex is not None else 0)''',
"опрос в фон")

sub('        sig, out_raw, pid = await asyncio.to_thread(work)',
    '        sig, out_raw, pid, _b0, _exid = await asyncio.to_thread(work)',
    "распаковка")

sub('''    STATE_DATA.pop(uid, None)
    if sig == "paper":''',
'''    STATE_DATA.pop(uid, None)
    if tchain == "ton" and str(sig).startswith("ton:"):
        await render(cb.bot, chat_id, uid,
                     f"{em('check', '✅')} <b>Отправлено</b>\\n<code>{mint}</code>\\n{DIV}\\n"
                     f"потрачено: <b>{sol_str(lamports / LAMPORTS)} {unit_of(tchain)}</b>\\n"
                     f"<a href=\\"{_tx_url(sig)}\\">транзакция</a>\\n{DIV}\\n"
                     "<i>Жду подтверждения сети — карточка появится сама.</i>", kb_busy())
        asyncio.create_task(_ton_settle(cb.bot, uid, chat_id, wid, mint, lamports,
                                        pid, sig, out_raw, _b0, _exid))
        return
    if sig == "paper":''',
"ранний ответ")

sub('''@dp.callback_query(F.data.startswith("a:"))''',
'''async def _ton_settle(bot, uid, chat_id, wid, mint, lamports, pid, sig, out_raw, b0, ex_id):
    def _poll():
        c = _conn()
        try:
            wa = c.execute("SELECT address FROM wallets WHERE id = ?", (wid,)).fetchone()
            addr = wa["address"]
            have = 0
            for _ in range(9):
                try:
                    have = TT.token_balance(addr, mint) - b0
                except Exception:
                    have = 0
                if have > 0:
                    break
                time.sleep(1.0)
            if have <= 0:
                c.execute("DELETE FROM positions WHERE id = ? AND status = 'pending'", (pid,))
                c.commit()
                return None
            try:
                dec = int(TT.token_meta(mint).get("decimals") or 9)
            except Exception:
                dec = 9
            if ex_id:
                row = c.execute("SELECT amount_raw, spent_lamports FROM positions WHERE id = ?",
                                (ex_id,)).fetchone()
                if row:
                    oa = int(row["amount_raw"] or 0) + have
                    osp = int(row["spent_lamports"] or 0) + int(lamports)
                    c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?, spent_lamports = ?,"
                              " spent_start = ?, entry_price = ?, token_decimals = ? WHERE id = ?",
                              (oa, oa, osp, osp, Pos.entry_price(osp, oa, dec), dec, ex_id))
                    c.execute("DELETE FROM positions WHERE id = ?", (pid,))
                    c.commit()
                    return ex_id
            ep = Pos.entry_price(int(lamports), have, dec)
            c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?, spent_start = ?,"
                      " entry_price = ?, token_decimals = ?, base_bal = ?, status = 'open'"
                      " WHERE id = ?", (have, have, int(lamports), ep, dec, b0, pid))
            c.commit()
            return pid
        finally:
            c.close()

    try:
        oid = await asyncio.to_thread(_poll)
    except Exception as e:
        await render(bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Не подтвердилось</b>\\n<code>{str(e)[:160]}</code>", kb_back())
        return
    if not oid:
        await render(bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Жетоны не пришли</b>\\n"
                     f"<a href=\\"{_tx_url(sig)}\\">транзакция</a>\\n\\n"
                     "<i>Своп ушёл, но баланс токена не вырос — позиция не открыта.</i>", kb_back())
        return
    STATE_DATA.setdefault(uid, {})["pos_id"] = oid
    _p, _c, _k = await ton_pos_card(uid, oid, sig)
    if _p:
        await render(bot, chat_id, uid, _c, _k, img=_p)
    else:
        await render(bot, chat_id, uid, _c, _k)


@dp.callback_query(F.data.startswith("a:"))''',
"фоновая задача")

s = I.read_text(encoding="utf-8")
W = {"отправлено": {"en": "sent", "zh": "已发送", "es": "enviado", "tr": "gönderildi"},
     "жду": {"en": "waiting", "zh": "等待", "es": "espero", "tr": "bekliyorum"},
     "подтверждения": {"en": "confirmation", "zh": "确认", "es": "confirmación", "tr": "onay"},
     "карточка": {"en": "card", "zh": "卡片", "es": "tarjeta", "tr": "kart"},
     "появится": {"en": "will appear", "zh": "会出现", "es": "aparecerá", "tr": "görünecek"},
     "сама": {"en": "by itself", "zh": "自动", "es": "sola", "tr": "kendi"},
     "подтвердилось": {"en": "confirmed", "zh": "已确认", "es": "confirmado", "tr": "onaylandı"}}
add = []
for w, tr in W.items():
    if '"%s"' % w in s:
        continue
    add.append('_EXTRA.setdefault("%s", %s)' % (w, repr(tr).replace("'", '"')))
    add.append('if not any("%s" == _k for _k, _ in _B):' % w)
    add.append('    _B.append(("%s", re.compile(re.escape("%s"), re.I)))' % (w, w))
if add:
    add.append('_EXTRA_PAT = re.compile("|".join(_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)')
    I.write_text(s.rstrip("\n") + "\n\n" + "\n".join(add) + "\n", encoding="utf-8")
    print("слов добавлено:", len(add) // 3)

P.write_text(src, encoding="utf-8")
for f in ("tg.py", "services/i18n.py"):
    subprocess.run([PY, "-m", "py_compile", f], check=True)
print("py_compile ok")
