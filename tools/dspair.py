"""Fall back to dexscreener when gecko has not indexed the TON token yet.

Run: ./.venv/bin/python tools/dspair.py
"""
import io

P = "services/tokeninfo.py"
s = io.open(P, encoding="utf-8").read()
a = '    if not out.get("pair"):\n        try:\n            r = requests.get(f"{TONA}/v2/rates"'
assert s.count(a) == 1, "anchor: %d" % s.count(a)
BLOCK = '''    if not out.get("pair"):
        try:
            _r2 = requests.get(DS.format(addr), timeout=8)
            if _r2.status_code == 200:
                _ps = [x for x in ((_r2.json() or {}).get("pairs") or [])
                       if (x.get("chainId") or "") == "ton"]
                if _ps:
                    _p2 = max(_ps, key=lambda x: _f((x.get("liquidity") or {}).get("usd")))
                    out["pair"] = _p2
        except Exception:
            pass
'''
s = s.replace(a, BLOCK + a)
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
