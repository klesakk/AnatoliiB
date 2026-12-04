import pathlib
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

old = '''async def _new_pools() -> list[dict]:
    def get():'''
assert s.count(old) == 1, "new_pools"
s = s.replace(old, '''TONCENTER_TX = "https://toncenter.com/api/v3/transactions"
PUMP_BUY_OP = "0xcc1a97ae"


def _pump_feed() -> list[dict]:
    """Свежие покупки по кривой stonks.pump: account транзакции — сам минтинт."""
    try:
        r = requests.get(TONCENTER_TX,
                         params={"opcode": PUMP_BUY_OP, "limit": 20, "sort": "desc"},
                         timeout=8, headers={"Accept": "application/json"})
        if r.status_code != 200:
            print("pump feed", r.status_code, flush=True)
            return []
        rows = (r.json() or {}).get("transactions") or []
    except Exception as e:
        print("pump feed:", repr(e)[:80], flush=True)
        return []
    out, dedup = [], set()
    for t in rows:
        raw = t.get("account") or ""
        if not raw or raw in dedup:
            continue
        dedup.add(raw)
        try:
            mint = ton.addr_friendly(raw)
        except Exception:
            continue
        if not mint or mint == NATIVE_TON:
            continue
        out.append({"mint": mint, "liq": 0.0, "dex": "stonks-pump"})
    return out


async def _new_pools() -> list[dict]:
    feed = await asyncio.to_thread(_pump_feed)
    if feed:
        return feed

    def get():''')

old = '''                            if liq < int(u.get("min_liq", 300)):'''
assert s.count(old) == 1, "liq filter"
s = s.replace(old, '''                            if liq and liq < int(u.get("min_liq", 300)):''')
P.write_text(s, encoding="utf-8")
print("patched feed")
