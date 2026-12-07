import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:45], s.count(a))
    s = s.replace(a, b, n)

r('def migrate():\n    c = _conn()',
  'def migrate():\n    c = _conn()\n    c.execute("PRAGMA journal_mode=WAL")\n    c.execute("PRAGMA synchronous=NORMAL")')
r('        info = await asyncio.to_thread(TI.fetch, mint)',
  '        info = await asyncio.to_thread(_info_cached, mint)', s.count('        info = await asyncio.to_thread(TI.fetch, mint)'))

a = '''            rows, snap = await asyncio.to_thread(work)
            for addr, wid, owner in rows:
                try:
                    cur = float(ton.balance(addr))
                except Exception:
                    continue
                try:
                    js = {}
                    for _j in ton.jettons(addr):
                        _m = _j["mint"]
                        try:
                            _m = ton.addr_friendly(_m)
                        except Exception:
                            pass
                        js[_m] = int(_j["amount"])
                except Exception:
                    js = None'''
assert s.count(a) == 1
s = s.replace(a, '''            rows, snap = await asyncio.to_thread(work)

            async def _snap(a):
                try:
                    _b2 = float(await asyncio.to_thread(ton.balance, a))
                except Exception:
                    _b2 = None
                try:
                    _j2 = await asyncio.to_thread(ton.jettons, a)
                except Exception:
                    _j2 = None
                return _b2, _j2

            _sn = await asyncio.gather(*[_snap(a) for a, _w0, _o0 in rows])
            for (addr, wid, owner), (cur, _jj) in zip(rows, _sn):
                if cur is None:
                    continue
                js = None
                if _jj is not None:
                    try:
                        js = {}
                        for _j in _jj:
                            _m = _j["mint"]
                            try:
                                _m = ton.addr_friendly(_m)
                            except Exception:
                                pass
                            js[_m] = int(_j["amount"])
                    except Exception:
                        js = None''', 1)
p.write_text(s, encoding="utf-8")
print("tg ok")
c = pathlib.Path("services/chart.py"); q = c.read_text(encoding="utf-8")
n = q.count('img.save(path, "PNG")')
q = q.replace('img.save(path, "PNG")', 'img.save(path, "JPEG", quality=86, optimize=True)')
q = q.replace('%d.png"', '%d.jpg"')
c.write_text(q, encoding="utf-8")
print("jpg:", n)
