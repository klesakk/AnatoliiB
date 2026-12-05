import pathlib
p = pathlib.Path("/opt/pumprdr/tg.py")
s = p.read_text(encoding="utf-8")

a1 = '''    rows = await asyncio.to_thread(work)
    if not rows:
        STATE_DATA.setdefault(uid, {})["pending"] = mode
        await screen_need_wallet(bot, uid, chat_id, mode)
        return
    if len(rows) == 1:'''
assert s.count(a1) == 1
n1 = '''    rows = await asyncio.to_thread(work)
    chain = await asyncio.to_thread(chain_of, uid)
    rows = [w for w in rows if (w.get("chain") or "sol") == chain]
    if not rows:
        STATE_DATA.setdefault(uid, {})["pending"] = mode
        await screen_need_wallet(bot, uid, chat_id, mode)
        return
    cur = await _active_wid(uid)
    rows.sort(key=lambda w: 0 if w["id"] == cur else 1)
    if len(rows) == 1:'''
s = s.replace(a1, n1)

a2 = '''    buttons = [[Btn(short(w["address"], 6), f"{prefix}:{w['id']}", "wal")] for w in rows]'''
assert s.count(a2) == 1
n2 = '''    buttons = [[Btn(("● " if w["id"] == cur else "") + short(w["address"], 8),
                   f"{prefix}:{w['id']}", "wal",
                   "success" if w["id"] == cur else "primary")] for w in rows]'''
s = s.replace(a2, n2)
p.write_text(s, encoding="utf-8")
print("ok")
