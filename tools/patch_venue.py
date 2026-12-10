p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()

old = '''    try:
        if dedust_pool(mint):
            if len(_VENUE) > 500:
                _VENUE.clear()
            _VENUE[mint] = (time.time(), "dedust")
            return "dedust"
    except Exception:
        pass
    try:
        if _dd_pair(mint):
            if len(_VENUE) > 500:
                _VENUE.clear()
            _VENUE[mint] = (time.time(), "omni")
            return "omni"
    except Exception:
        pass
    v = ""
    ops = _ops_of(mint)
    if ops & {DEX_BUY, DEX_SELL}:
        v = "dex"
    elif ops:
        v = "presale"
    else:
        try:
            if dedust_pool(mint):
                v = "dedust"
        except Exception:
            v = ""
'''
assert s.count(old) == 1
new = '''    v = ""
    _p = ""
    try:
        _p = _dd_pair(mint)
    except Exception:
        _p = ""
    if _p:
        try:
            v = "dedust" if _dd_reserves(_p) else "omni"
        except Exception:
            v = "omni"
    if not v:
        ops = _ops_of(mint)
        if ops & {DEX_BUY, DEX_SELL}:
            v = "dex"
        elif ops:
            v = "presale"
'''
s = s.replace(old, new)

old = '''            if "вольта" not in str(_ve):
                raise
            return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    if _v0 == "omni":
        return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)'''
assert s.count(old) == 1
new = '''            if "вольта" not in str(_ve):
                raise
            _VENUE.pop(mint, None)
            return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    if _v0 == "omni":
        try:
            return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
        except Exception:
            _VENUE.pop(mint, None)
            _pp = ""
            try:
                _pp = _dd_pair(mint)
            except Exception:
                _pp = ""
            if not _pp:
                raise
            return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)'''
s = s.replace(old, new)

open(p, "w").write(s)
print("patched")
