import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)

r('            if isinstance(_v, str) and len(_v) > 1 and re.search(r"[А-Яа-яЁёA-Za-z]", _v):',
  '            if (CUR["v"] != "ru" and isinstance(_v, str) and len(_v) > 1\n                    and re.search(r"[А-Яа-яЁёA-Za-z]", _v)):')

r('_INFO_C: dict = {}', '_INFO_C: dict = {}\n_CARD_C: dict = {}')

i = s.index('    chart = ""\n    net = _net0\n')
j = s.index('    if pl:\n        _wk = (mint, int(time.time() // 30))', i)
lines = s[i:j].split("\n")
head = lines[:2]
body = ["    " + ln if ln.strip() else ln for ln in lines[2:]]
new = ("\n".join(head) + "\n    pl, cd = None, []\n    _hc = _CARD_C.get(mint)\n"
       "    if _hc and time.time() - _hc[0] < 15:\n        chart = _hc[1]\n    else:\n"
       + "\n".join(body)
       + "\n        if chart:\n            _CARD_C[mint] = (time.time(), chart)\n")
s = s[:i] + new + s[j:]

a = '''                for r in rows:
                    try:
                        pnl = await asyncio.to_thread(Pos.pnl_pct, rpc, r)
                    except Exception:
                        continue
                    if pnl is None:
                        continue'''
assert s.count(a) == 1
s = s.replace(a, '''                _sem2 = asyncio.Semaphore(8)

                async def _p(r):
                    async with _sem2:
                        try:
                            return await asyncio.to_thread(Pos.pnl_pct, rpc, r)
                        except Exception:
                            return None

                _pnls = await asyncio.gather(*[_p(r) for r in rows])
                for r, pnl in zip(rows, _pnls):
                    if pnl is None:
                        continue''', 1)
p.write_text(s, encoding="utf-8")
print("tg ok")
