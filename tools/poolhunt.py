"""Find the pool contract among jetton holders when no pair is indexed.

Run: ./.venv/bin/python tools/poolhunt.py
"""
import io

P = "services/tokeninfo.py"
s = io.open(P, encoding="utf-8").read()

if "_find_pool(" in s:
    print("already in")
else:
    a = "def _fetch_ton(addr: str) -> dict:\n"
    assert s.count(a) == 1, "def: %d" % s.count(a)
    HELPER = '''_PF: dict = {}


def _find_pool(addr: str) -> str:
    hit = _PF.get(addr)
    if hit and time.time() - hit[0] < 3600:
        return hit[1]
    out = ""
    try:
        hd = requests.get(f"{TONA}/v2/jettons/{addr}/holders",
                          params={"limit": 8, "offset": 0}, timeout=8)
        if hd.status_code == 200:
            for it in ((hd.json() or {}).get("addresses") or [])[:8]:
                a0 = ((it.get("owner") or {}).get("address")) or ""
                if not a0 or a0 == addr:
                    continue
                try:
                    ev = requests.get(f"{TONA}/v2/accounts/{a0}/events",
                                      params={"limit": 12}, timeout=8)
                    if ev.status_code != 200:
                        continue
                    for e in ((ev.json() or {}).get("events") or []):
                        for act in (e.get("actions") or []):
                            if act.get("JettonSwap"):
                                out = a0
                                break
                        if out:
                            break
                except Exception:
                    continue
                if out:
                    break
    except Exception:
        pass
    _PF[addr] = (time.time(), out)
    return out


'''
    s = s.replace(a, HELPER + a)

    b = '''    if out.get("pair") and not out["pair"].get("pairAddress"):
        try:
            import services.ton_trading as _tt
            _cv = _tt.presale_of(addr)
            if _cv:
                out["pair"]["pairAddress"] = _cv
                out["pair"]["dexId"] = "curve"
        except Exception:
            pass
'''
    assert s.count(b) == 1, "curve block: %d" % s.count(b)
    s = s.replace(b, b + '''    if out.get("pair") and not out["pair"].get("pairAddress"):
        try:
            _pl = _find_pool(addr)
            if _pl:
                out["pair"]["pairAddress"] = _pl
                out["pair"]["dexId"] = "pool"
        except Exception:
            pass
''')
    io.open(P, "w", encoding="utf-8").write(s)
print("ok")
