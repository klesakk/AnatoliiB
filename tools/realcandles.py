"""Real per-timeframe candles for master-curve tokens, honest y-range, no synthetic bars.

Run: ./.venv/bin/python tools/realcandles.py
"""
import io

C = "services/chart.py"
T = "services/tokeninfo.py"
s = io.open(C, encoding="utf-8").read()
t = io.open(T, encoding="utf-8").read()
assert "_dex_trades(" not in s, "already applied"

DEX = '''_DT: dict = {}
_MASTER: dict = {}


def _is_master(addr: str) -> bool:
    """True when the account is a jetton master (the master itself is the curve)."""
    v = _MASTER.get(addr)
    if v is not None:
        return v
    try:
        r = requests.get("https://tonapi.io/v2/accounts/%s" % addr, timeout=5)
        if r.status_code != 200:
            return False
        v = "jetton_master" in ((r.json() or {}).get("interfaces") or [])
    except Exception:
        return False
    _MASTER[addr] = v
    return v


def _dex_trades(pool: str) -> list:
    """Buys on a master-curve token: (ts, TON per token, TON amount), oldest first."""
    hit = _DT.get(pool)
    if hit and time.time() - hit[0] < 90:
        return hit[1]
    trades = []
    for pg in range(6):
        try:
            r = requests.get("https://toncenter.com/api/v3/transactions",
                             params={"account": pool, "limit": 100, "offset": pg * 100,
                                     "include_msg_body": "true"}, timeout=12)
        except Exception:
            break
        if r.status_code != 200:
            break
        txs = (r.json() or {}).get("transactions") or []
        for tx in txs:
            im = tx.get("in_msg") or {}
            ts = int(im.get("created_at") or 0)
            vin = int(im.get("value") or 0)
            if not ts or not vin:
                continue
            jout = 0
            for om in tx.get("out_msgs") or []:
                d = ((om.get("message_content") or {}).get("decoded") or {})
                if d.get("@type") in ("jetton_transfer", "jetton_internal_transfer"):
                    _a = d.get("amount")
                    jout = int(_a.get("value") or 0) if isinstance(_a, dict) else int(_a or 0)
                    break
            if jout > 0:
                trades.append((ts, vin / jout, vin / 1e9))
        if len(txs) < 100:
            break
        time.sleep(0.4)
    trades.sort()
    if not trades and hit:
        return hit[1]
    _DT[pool] = (time.time(), trades)
    return trades


def _dex_candles(pool: str, tf: str = "15", limit: int = 80) -> list:
    """Real candles by timeframe step; intervals without trades are skipped."""
    trades = _dex_trades(pool)
    if not trades:
        return []
    step = _SECS.get(tf, 900)
    k = _tonusd() or 1.0
    buckets: dict = {}
    for ts, p, v in trades:
        b = ts - ts % step
        p = p * k
        row = buckets.get(b)
        if row is None:
            buckets[b] = [p, p, p, p, v]
        else:
            if p > row[1]:
                row[1] = p
            if p < row[2]:
                row[2] = p
            row[3] = p
            row[4] += v
    out = []
    prev = 0.0
    for b in sorted(buckets):
        o, h, l, c, v = buckets[b]
        if prev:
            o = prev
        prev = c
        out.append({"t": b, "o": o, "h": max(h, o), "l": min(l, o), "c": c, "v": v})
    return out[-limit:]


'''
i = s.index("def _dex_candles(")
j = s.index("def _ton_candles(", i)
s = s[:i] + DEX + s[j:]

HOOK = '''    if net == "ton" and _is_master(pool):
        data = _dex_candles(pool, tf, limit)
        if data:
            _CACHE[key] = (time.time(), data)
            return data
        return hit[1] if hit and hit[1] else []
'''
i = s.index("def candles(")
j = s.index("    disk, _dage = _disk_get(net, pool, tf)\n", i)
s = s[:j] + HOOK + s[j:]

PNG = '''    if not data:
        _p0 = float(meta.get("price") or 0) or 1.0
        data = [{"t": int(time.time()), "f": 1, "o": _p0, "h": _p0, "l": _p0, "c": _p0}]
    n = len(data)
    _rl = [c for c in data if not c.get("f")] or data
    lo = min(float(c["l"]) for c in _rl)
    hi = max(float(c["h"]) for c in _rl)
    if hi <= 0:
        hi = 1.0
    if lo <= 0:
        lo = hi * 0.5
    if hi <= lo:
        hi = lo * 1.02
        lo = lo * 0.98
    _pd = (hi - lo) * 0.08
    hi += _pd
    lo = max(lo - _pd, lo * 0.9)
    span = (hi - lo) or 1.0
    import math as _m3
    _lg = (hi / lo) > 3.0
    _lh = _m3.log10(hi)
    _ll = _m3.log10(lo)

    def y(v):
        v = max(float(v), lo * 1e-3)
        if _lg:
            t = (_m3.log10(v) - _ll) / ((_lh - _ll) or 1.0)
        else:
            t = (v - lo) / span
        return bot - max(0.0, min(1.0, t)) * (bot - top)

    for i2 in range(4):
        lv = (10 ** (_ll + (_lh - _ll) * i2 / 3)) if _lg else (lo + span * i2 / 3)
'''
p0 = s.index("def png(")
b1 = s.index("    bot = h - 44 - volh\n", p0) + len("    bot = h - 44 - volh\n")
f0 = s.index("    for i2 in range(4):\n", b1)
l0 = s.index("        lv = ", f0)
l1 = s.index("\n", l0) + 1
assert l1 - b1 < 5000, "png layout: %d" % (l1 - b1)
s = s[:b1] + PNG + s[l1:]

old = '''            _cs = _ch._dex_candles(out["pair"]["pairAddress"], "15", 2)
            if _cs:
                _pr = float(_cs[-1]["c"])
                out["pair"]["priceUsd"] = repr(_pr)
'''
assert t.count(old) == 1, "tokeninfo: %d" % t.count(old)
t = t.replace(old, '''            _tr = _ch._dex_trades(out["pair"]["pairAddress"])
            if _tr:
                _pn = float(_tr[-1][1])
                out["pair"]["priceNative"] = repr(_pn)
                _pr = _pn * float(_ch._tonusd() or 0)
                if _pr:
                    out["pair"]["priceUsd"] = repr(_pr)
''')

io.open(C, "w", encoding="utf-8").write(s)
io.open(T, "w", encoding="utf-8").write(t)
print("ok")
