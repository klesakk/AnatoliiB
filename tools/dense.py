"""Dense candle series over the whole span for the external DEX.

Run: ./.venv/bin/python tools/dense.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

i = s.index("def _dex_candles(")
j = s.index("def _ton_candles(", i)

NEW = '''def _dex_candles(pool: str, tf: str = "15", limit: int = 80) -> list:
    """Dense candles from pool transactions: TON in vs jettons out and back."""
    step = _SECS.get(tf, 900)
    trades = []
    off = 0
    got = 0
    while got < 600 and off < 500:
        try:
            r = requests.get("https://toncenter.com/api/v3/transactions",
                             params={"account": pool, "limit": 100, "offset": off,
                                     "include_msg_body": "true"}, timeout=12)
        except Exception:
            break
        if r.status_code != 200:
            break
        txs = (r.json() or {}).get("transactions") or []
        if not txs:
            break
        for tx in txs:
            im = tx.get("in_msg") or {}
            ts = int(im.get("created_at") or 0)
            if not ts:
                continue
            vin = int(im.get("value") or 0)
            jin = 0
            din = ((im.get("message_content") or {}).get("decoded") or {})
            if din.get("@type") in ("jetton_transfer", "jetton_internal_transfer"):
                _a = din.get("amount")
                jin = int(_a.get("value") or 0) if isinstance(_a, dict) else int(_a or 0)
            vout = 0
            jout = 0
            for om in tx.get("out_msgs") or []:
                d = ((om.get("message_content") or {}).get("decoded") or {})
                if d.get("@type") in ("jetton_transfer", "jetton_internal_transfer") and not jout:
                    _a = d.get("amount")
                    jout = int(_a.get("value") or 0) if isinstance(_a, dict) else int(_a or 0)
                if not vout and om.get("value"):
                    vout = int(om.get("value") or 0)
            p = 0.0
            if vin and jout:
                p = vin / jout
            elif jin and vout:
                p = vout / jin
            if p > 0:
                trades.append((ts, p))
        off += 100
        got += len(txs)
        if len(txs) < 100:
            break
    if not trades:
        return []
    trades.sort()
    n = max(8, limit)
    t0 = trades[0][0]
    t1 = max(trades[-1][0], int(time.time()))
    if t1 - t0 < n * step:
        t0 = t1 - n * step
    size = max(1.0, (t1 - t0) / float(n))
    out = []
    prev = trades[0][1]
    i = 0
    for k in range(n):
        a = t0 + k * size
        b = a + size
        o = prev
        hi = 0.0
        lo = 0.0
        cl = 0.0
        while i < len(trades) and trades[i][0] < b:
            ts, p = trades[i]
            if ts >= a:
                if not hi:
                    hi = lo = p
                else:
                    hi = max(hi, p)
                    lo = min(lo, p)
                cl = p
            i += 1
        if not cl:
            cl = o
            hi = o
            lo = o
        hi = max(hi, o, cl)
        lo = min(lo, o, cl)
        pad = (hi or 1.0) * 0.0004
        out.append({"t": int(a), "o": o, "h": hi + pad, "l": max(lo - pad, 1e-12),
                    "c": cl, "f": 0 if cl != o else 1})
        prev = cl
    return out


'''
s = s[:i] + NEW + s[j:]

c = "    thin = sum(1 for c in data if not c.get(\"f\")"
assert s.count(c) == 1, "thin: %d" % s.count(c)
s = s.replace(c, "    thin = sum(1 for c in data if not c.get(\"f\")")
s = s.replace('float(c.get("h") or 0) != float(c.get("l") or 0)) < 12',
              'float(c.get("h") or 0) != float(c.get("l") or 0)) < 4')
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
