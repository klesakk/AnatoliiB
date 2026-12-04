import pathlib
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

i = s.index("PUMP_BUY_OP = ")
j = s.index("async def _new_pools() -> list[dict]:")
new = '''PUMP_MASTER = "0:A35F5CA51041DC966A8DA5B9ACB9E661E2464CB6F75485166E2CB70043050E23"


def _pump_feed() -> list[dict]:
    """Новые токены stonks.pump: исходящие деплои мастера — адреса новых минтинтов."""
    try:
        r = requests.get(TONCENTER_TX,
                         params={"account": PUMP_MASTER, "limit": 20, "sort": "desc"},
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
        for o in t.get("out_msgs") or []:
            d = o.get("destination") or {}
            raw = d.get("address") if isinstance(d, dict) else d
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


'''
s = s[:i] + new + s[j:]

old = '''                    try:
                        if not await asyncio.to_thread(TT.is_curve, mint):
                            continue
                    except Exception:
                        continue'''
assert s.count(old) == 1, "gate"
s = s.replace(old, '''                    try:
                        await asyncio.to_thread(TT.bonding_data, mint)
                    except Exception:
                        continue''')
P.write_text(s, encoding="utf-8")
print("patched master")
