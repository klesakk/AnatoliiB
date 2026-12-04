import pathlib

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

old_load = "def _load(path: str) -> dict:"
assert s.count(old_load) == 1, "load"
s = s.replace(old_load, '''def _save_json(path: str, data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def _load(path: str) -> dict:''')

start = s.index("async def _ton_buys(")
end = s.index("async def copy_loop(")
new = '''_PRESALE_MINT = os.path.join("data", "presale_mint.json")


def _mint_by_presale(contract: str, tgt: str) -> str:
    """Минт по контракту пресейла: ищем jetton-перевод обратно на цель."""
    cache = _load(_PRESALE_MINT)
    hit = cache.get(contract)
    if hit:
        return hit
    try:
        d = ton._get(f"/v2/accounts/{ton.raw(contract)}/events", params={"limit": 20}) or {}
    except Exception:
        return ""
    for e in d.get("events") or []:
        for a in e.get("actions") or []:
            jt = a.get("JettonTransfer") or {}
            m = ((jt.get("jetton") or {}).get("address")) or ""
            rc = ((jt.get("recipient") or {}).get("address")) or ""
            if not m or not rc:
                continue
            try:
                if ton.raw(rc) != ton.raw(tgt):
                    continue
            except Exception:
                continue
            try:
                out = ton.addr_friendly(m)
            except Exception:
                continue
            cache[contract] = out
            _save_json(_PRESALE_MINT, cache)
            return out
    return ""


async def _ton_buys(addr: str, seen: set[str], cursor: dict) -> list[str]:
    def get():
        return ton._get(f"/v2/accounts/{ton.raw(addr)}/events", params={"limit": 20}) or {}

    try:
        d = await asyncio.to_thread(get)
    except Exception as e:
        print("copy http", repr(e)[:70], flush=True)
        return []
    evs = d.get("events") or []
    base = int(cursor.get("lt") or 0)
    if evs:
        top = max(int(e.get("lt") or 0) for e in evs)
        if top > base:
            cursor["lt"] = top
    out = []
    for e in evs:
        lt = int(e.get("lt") or 0)
        if base and lt <= base:
            continue
        eid = e.get("event_id")
        if not eid or eid in seen:
            continue
        seen.add(eid)
        acts = e.get("actions") or []
        if not _spent(acts, addr):
            continue
        for a in acts:
            js = a.get("JettonSwap") or {}
            if js.get("ton_in"):
                m = ((js.get("jetton_master_out") or {}).get("address")) or ""
                if m:
                    try:
                        out.append(ton.addr_friendly(m))
                    except Exception:
                        pass
                continue
            tt = a.get("TonTransfer") or {}
            src = ((tt.get("sender") or {}).get("address")) or ""
            dst = tt.get("recipient") or {}
            if not src or dst.get("is_wallet", True):
                continue
            try:
                if ton.raw(src) != ton.raw(addr):
                    continue
            except Exception:
                continue
            m = await asyncio.to_thread(_mint_by_presale, dst.get("address") or "", addr)
            if m:
                out.append(m)
    if len(seen) > 400:
        for _ in range(len(seen) - 200):
            seen.pop()
    return out


'''
s = s[:start] + new + s[end:]

old_c = '''                seen = _seen_ev.setdefault(uid, set())
                if _seen_tgt.get(uid) != target:
                    seen.clear()
                    _seen_tgt[uid] = target
                first = not seen
                mints = await _ton_buys(target, seen)'''
assert s.count(old_c) == 1, "copy call"
s = s.replace(old_c, '''                seen = _seen_ev.setdefault(uid, set())
                if _seen_tgt.get(uid) != target:
                    seen.clear()
                    _seen_tgt[uid] = target
                cur = _seen_cur.setdefault(uid, {})
                first = not seen
                mints = await _ton_buys(target, seen, cur)''')

old_s = '''_seen_ev: dict[int, set[str]] = {}
_seen_tgt: dict[int, str] = {}'''
assert s.count(old_s) == 1, "seen decl"
s = s.replace(old_s, '''_seen_ev: dict[int, set[str]] = {}
_seen_tgt: dict[int, str] = {}
_seen_cur: dict[int, dict] = {}''')

P.write_text(s, encoding="utf-8")
print("patched copy source")
