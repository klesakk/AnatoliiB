import pathlib

P = pathlib.Path("services/ton_trading.py")
s = P.read_text(encoding="utf-8")

old = '''def presale_of(mint: str) -> str:
    if mint in _PRESALE:
        return _PRESALE[mint]'''
assert s.count(old) == 1, "presale head"
s = s.replace(old, '''def presale_of(mint: str) -> str:
    hit = _PRESALE.get(mint)
    if hit and time.time() - hit[0] < 900:
        return hit[1]''')

old2 = '''        r = requests.get("https://tonapi.io/v2/accounts/%s/events" % mint,
                         params={"limit": 15}, timeout=8)
        if r.status_code == 200:'''
assert s.count(old2) == 1, "presale events"
s = s.replace(old2, '''        r = requests.get("https://tonapi.io/v2/accounts/%s/events" % mint,
                         params={"limit": 15}, timeout=8, headers=ton._hdr())
        if r.status_code == 429:
            time.sleep(0.8)
            r = requests.get("https://tonapi.io/v2/accounts/%s/events" % mint,
                             params={"limit": 15}, timeout=8, headers=ton._hdr())
        if r.status_code == 200:''')

old3 = '''            t = requests.get("https://tonapi.io/v2/blockchain/transactions/%s" % h,
                             timeout=8).json()
            dst = (t.get("in_msg") or {}).get("destination") or {}'''
assert s.count(old3) == 1, "presale tx"
s = s.replace(old3, '''            _r = requests.get("https://tonapi.io/v2/blockchain/transactions/%s" % h,
                              timeout=8, headers=ton._hdr())
            if _r.status_code != 200:
                continue
            t = _r.json()
            dst = (t.get("in_msg") or {}).get("destination") or {}''')

old4 = '''    if not out:
        try:
            bonding_data(mint)
            out = mint
        except Exception:
            return out
    _PRESALE[mint] = out
    return out'''
assert s.count(old4) == 1, "presale tail"
s = s.replace(old4, '''    if not out:
        try:
            bonding_data(mint)
        except Exception:
            return ""
        _PRESALE[mint] = (time.time(), mint)
        return mint
    _PRESALE[mint] = (time.time(), out)
    return out''')

P.write_text(s, encoding="utf-8")
print("patched presale")
