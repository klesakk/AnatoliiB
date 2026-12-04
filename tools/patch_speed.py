import pathlib

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
if "def _guarded" in s:
    print("already patched")
    raise SystemExit(0)

assert s.count("_bal_cached(") == 2, "баланс не заменён, сначала sed"

anchor = "async def snipe_loop(bot, cfg, slip: int):\n"
assert s.count(anchor) == 1, "snipe_loop"
s = s.replace(anchor, '''import random

_sem = asyncio.Semaphore(4)
_bal_cache: dict[int, tuple[int, float]] = {}


def _bal_cached(wid: int, addr: str, ttl: float = 5.0) -> int:
    hit = _bal_cache.get(wid)
    if hit and time.time() - hit[1] < ttl:
        return hit[0]
    b = int(ton.balance(addr) * NANO)
    _bal_cache[wid] = (b, time.time())
    return b


def _bal_drop(wid: int) -> None:
    _bal_cache.pop(wid, None)


async def _guarded(*a, **kw):
    async with _sem:
        return await _buy_ton(*a, **kw)


''' + anchor)

old = '            pid = c.execute("SELECT last_insert_rowid()").fetchone()[0]\n'
assert s.count(old) == 1, "pid"
s = s.replace(old, old + '            _bal_drop(w["id"])\n')

old = """                        for uid, u in active.items():
                            if liq < int(u.get("min_liq", 300)):
                                continue
                            if await asyncio.to_thread(_has_open, cfg, uid, mint):
                                continue
                            await _buy_ton(bot, cfg, uid, mint,
                                           int(u.get("amount", 10_000_000)), "снайп", liq,
                                           p.get("dex", ""))
                        bought.add(mint)
"""
assert s.count(old) == 1, "snipe fanout"
s = s.replace(old, """                        jobs = []
                        for uid, u in active.items():
                            if liq < int(u.get("min_liq", 300)):
                                continue
                            if await asyncio.to_thread(_has_open, cfg, uid, mint):
                                continue
                            jobs.append(_guarded(bot, cfg, uid, mint,
                                                 int(u.get("amount", 10_000_000)),
                                                 "снайп", liq, p.get("dex", "")))
                        if jobs:
                            await asyncio.gather(*jobs, return_exceptions=True)
""")

old = """                        if pair:
                            kind, _ = TI.verdict(info)
                            if kind == "bad":
                                continue
"""
assert s.count(old) == 1, "verdict"
s = s.replace(old, "                        bought.add(mint)\n" + old)

for a, b in (("        await asyncio.sleep(25)\n", "        await asyncio.sleep(4 + random.random())\n"),
             ("        await asyncio.sleep(45)\n", "        await asyncio.sleep(3 + random.random())\n")):
    assert s.count(a) == 1, a.strip()
    s = s.replace(a, b)

P.write_text(s, encoding="utf-8")
print("patched")
