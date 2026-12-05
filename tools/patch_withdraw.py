import pathlib

p = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
s = p.read_text(encoding="utf-8")
old = '''def withdraw(conn, cfg, wallet_id, to, nano):
    row, phrase = _phrase(conn, cfg, wallet_id)
    return _send(phrase, row["derivation_index"], ton.raw(to), int(nano), None,
                  row["version"] or "")'''
new = '''def withdraw(conn, cfg, wallet_id, to, nano):
    row, phrase = _phrase(conn, cfg, wallet_id)
    nano = int(nano)
    if nano <= 0:
        raise SwapError("нулевой объём")
    to = ton.raw(ton.addr_friendly(to))
    st = None
    for _try in range(2):
        r = _send(phrase, row["derivation_index"], to, nano, None, row["version"] or "")
        h = r.get("hash") or ""
        if isinstance(h, dict):
            h = h.get("hash") or ""
        st = _msg_ok(h) if h else None
        if st is None:
            sq = int(r.get("seqno") or 0)
            for _i in range(8):
                try:
                    if sq and ton.seqno(row["address"], fresh=True) > sq:
                        st = "ok"
                        break
                except Exception:
                    pass
                time.sleep(1.0)
        if st == "ok":
            return r
        if st == "fail":
            raise SwapError("перевод не прошёл")
    raise SwapError("перевод не подтвердился")'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")

t = pathlib.Path("/opt/pumprdr/tg.py")
u = t.read_text(encoding="utf-8")
o2 = '''    STATE_DATA.pop(uid, None)
    await screen_main(m.bot, uid, chat_id,
                      f"{em('check', '✅')} <b>Отправлено {sol_str(lamports / LAMPORTS)} {unit_of(chain_of(uid))}</b>\\n"
                      f"<a href=\\"{_tx_url(sig)}\\">транзакция</a>")'''
n2 = '''    STATE_DATA.pop(uid, None)
    _wkb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Кошельки", "m:wal", "wal", "primary")],
        [Btn("Меню", "m:main", "home", "primary")]])
    await render(m.bot, chat_id, uid,
                 f"{em('check', '✅')} <b>Отправлено {sol_str(lamports / LAMPORTS)} {unit_of(chain_of(uid))}</b>\\n"
                 f"<a href=\\"{_tx_url(sig)}\\">транзакция</a>", _wkb)'''
assert u.count(o2) == 1
t.write_text(u.replace(o2, n2), encoding="utf-8")
print("ok")
