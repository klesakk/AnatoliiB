from pathlib import Path

p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''def _snapshot_raw(mint: str) -> dict:
    try:
        if is_ton(mint):
            pr = (_fetch_ton(mint) or {}).get("pair") or {}
            if not pr:
                return {}
            return {"price": _f(pr.get("priceUsd")),
                    "liq": _f((pr.get("liquidity") or {}).get("usd")),
                    "fdv": _f(pr.get("fdv"))}''',
    '''def _snap_ton(addr: str) -> dict:
    try:
        r = requests.get(GT.format("ton", addr), headers={"Accept": "application/json"},
                         timeout=6)
        if r.status_code == 200:
            d = (r.json() or {}).get("data") or []
            if d:
                at = (max(d, key=lambda p: _f((p.get("attributes") or {})
                                              .get("reserve_in_usd")))
                      .get("attributes") or {})
                return {"price": _f(at.get("base_token_price_usd")),
                        "liq": _f(at.get("reserve_in_usd")),
                        "fdv": _f(at.get("fdv_usd"))}
    except Exception:
        pass
    try:
        r = requests.get(f"{TONA}/v2/rates",
                         params={"tokens": addr, "currencies": "usd"}, timeout=5)
        rt = ((r.json() or {}).get("rates") or {}).get(addr) or {}
        usd = (rt.get("prices") or {}).get("USD")
        if usd:
            return {"price": _f(usd), "liq": 0.0, "fdv": 0.0}
    except Exception:
        pass
    return {}


def _snapshot_raw(mint: str) -> dict:
    try:
        if is_ton(mint):
            return _snap_ton(mint)''',
    "snap light")

sub('''    hit = _SNAP.get(mint)
    if hit and _t.time() - hit[0] < 6:''',
    '''    hit = _SNAP.get(mint)
    if hit and _t.time() - hit[0] < 12:''',
    "snap ttl")

p.write_text(s, encoding="utf-8")
print("ok")
