from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")
if "_b0" in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''                _pid = _pc.lastrowid
                try:
                    if TT.is_curve(mint):''',
    '''                _w0 = c.execute("SELECT address FROM wallets WHERE id = ?", (wid,)).fetchone()
                _b0 = 0
                try:
                    _b0 = TT.token_balance(_w0["address"], mint)
                except Exception:
                    _b0 = 0
                _pid = _pc.lastrowid
                try:
                    if TT.is_curve(mint):''', "base read")

sub('''                for _ in range(3):
                    try:
                        _have = TT.token_balance(_w["address"], mint)
                    except Exception:
                        _have = 0
                    if _have > 0:
                        break
                    time.sleep(0.4)
                if _have <= 0:
                    return ("ton:" + (r.get("hash") or r["wallet"]),
                            int(r.get("out_raw") or 0), -_pid)''',
    '''                for _ in range(3):
                    try:
                        _have = TT.token_balance(_w["address"], mint) - _b0
                    except Exception:
                        _have = 0
                    if _have > 0:
                        break
                    time.sleep(0.4)
                if _have <= 0:
                    return ("ton:" + (r.get("hash") or r["wallet"]),
                            int(r.get("out_raw") or 0), -_pid, _b0)''', "delta")

sub('''        sig, out_raw, pid = await asyncio.to_thread(work)''',
    '''        _res = await asyncio.to_thread(work)
        sig, out_raw, pid = _res[0], _res[1], _res[2]
        _b0 = _res[3] if len(_res) > 3 else 0''', "unpack")

sub('''async def _await_fill(bot, uid: int, chat_id: int, wid: int, mint: str, pid: int,
                      lamports: int):''',
    '''async def _await_fill(bot, uid: int, chat_id: int, wid: int, mint: str, pid: int,
                      lamports: int, base: int = 0):''', "sig")

sub('''                    have = TT.token_balance(addr, mint)''',
    '''                    have = TT.token_balance(addr, mint) - base''', "fill read")

sub('''        asyncio.create_task(_await_fill(cb.bot, uid, chat_id, wid, mint, -pid, lamports))''',
    '''        asyncio.create_task(_await_fill(cb.bot, uid, chat_id, wid, mint, -pid, lamports, _b0))''',
    "task")

p.write_text(s, encoding="utf-8")
print("ok")
