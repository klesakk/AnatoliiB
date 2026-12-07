import pathlib
e = pathlib.Path("services/engines.py"); s = e.read_text(encoding="utf-8")
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:45], s.count(a))
    s = s.replace(a, b, n)
r('async def _say(bot, uid: int, text: str, kb=None):', '''_IC: dict = {}


def _info(mint: str) -> dict:
    hit = _IC.get(mint)
    if hit and time.time() - hit[0] < 20:
        return hit[1]
    v = TI.fetch(mint)
    if len(_IC) > 400:
        _IC.clear()
    _IC[mint] = (time.time(), v)
    return v


async def _say(bot, uid: int, text: str, kb=None):''')
r('                        info = await asyncio.to_thread(TI.fetch, mint)',
  '                        info = await asyncio.to_thread(_info, mint)')
r('        info = await asyncio.to_thread(TI.fetch, mint)',
  '        info = await asyncio.to_thread(_info, mint)')
e.write_text(s, encoding="utf-8")
print("eng ok")
t = pathlib.Path("tg.py"); g = t.read_text(encoding="utf-8")
a = "async def main():"
assert g.count(a) == 1
g = g.replace(a, '''def _clean_charts(max_age: float = 86400) -> None:
    try:
        now = time.time()
        for f in os.listdir("data/charts"):
            p = os.path.join("data/charts", f)
            if f.endswith(".png") and now - os.path.getmtime(p) > max_age:
                os.remove(p)
    except Exception:
        pass


async def main():''', 1)
b = "    migrate()"
assert g.count(b) == 1
g = g.replace(b, "    migrate()\n    asyncio.create_task(asyncio.to_thread(_clean_charts))", 1)
t.write_text(g, encoding="utf-8")
print("tg ok")
