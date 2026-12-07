import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('''                def stale(w=wid):
                    c = _conn()
                    try:
                        return [tuple(r) for r in c.execute(
                            "SELECT id, mint, spent_lamports FROM positions WHERE wallet_id = ?"
                            " AND status = 'open'"
                            " AND julianday('now') - julianday(opened_at) > 0.0035", (w,))]
                    finally:
                        c.close()
                for opid, omint, ospent in await asyncio.to_thread(stale):''',
  '''                def _rows(w=wid):
                    c = _conn()
                    try:
                        _st = [tuple(r) for r in c.execute(
                            "SELECT id, mint, spent_lamports FROM positions WHERE wallet_id = ?"
                            " AND status = 'open'"
                            " AND julianday('now') - julianday(opened_at) > 0.0035", (w,))]
                        _dp = [tuple(r) for r in c.execute(
                            "SELECT id, mint FROM positions WHERE wallet_id = ? AND status = 'open'"
                            " ORDER BY id DESC", (w,))]
                        return _st, _dp
                    finally:
                        c.close()
                _st, _dp = await asyncio.to_thread(_rows)
                for opid, omint, ospent in _st:''')
r('''                def dupes(w=wid):
                    c = _conn()
                    try:
                        return [tuple(r) for r in c.execute(
                            "SELECT id, mint FROM positions WHERE wallet_id = ? AND status = 'open'"
                            " ORDER BY id DESC", (w,))]
                    finally:
                        c.close()
                keep = {}
                for dpid, dmint in await asyncio.to_thread(dupes):''',
  '''                keep = {}
                for dpid, dmint in _dp:''')
r('        await asyncio.sleep(25)', '        await asyncio.sleep(35)')
p.write_text(s, encoding="utf-8")
print("ok")
