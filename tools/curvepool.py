"""Use the bonding-curve contract as the pool when no DEX pair is indexed.

Run: ./.venv/bin/python tools/curvepool.py
"""
import io

P = "services/tokeninfo.py"
s = io.open(P, encoding="utf-8").read()

if "_cv = _tt.presale_of(addr)" in s:
    print("already in")
else:
    i = s.index("def _fetch_ton(")
    j = s.index("\n    return out\n", i)
    BLOCK = '''    if out.get("pair") and not out["pair"].get("pairAddress"):
        try:
            import services.ton_trading as _tt
            _cv = _tt.presale_of(addr)
            if _cv:
                out["pair"]["pairAddress"] = _cv
                out["pair"]["dexId"] = "curve"
        except Exception:
            pass
    try:
        _pr = _f((out.get("pair") or {}).get("priceUsd"))
        _sup = _f(meta.get("total_supply")) / 1e9
        if _pr and _sup and out.get("pair") and not out["pair"].get("fdv"):
            out["pair"]["fdv"] = "%.2f" % (_pr * _sup)
    except Exception:
        pass
'''
    s = s[:j + 1] + BLOCK + s[j + 1:]
    io.open(P, "w", encoding="utf-8").write(s)
print("ok")
