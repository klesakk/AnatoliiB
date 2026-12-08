"""Candles for DEXes that swap via SmartContractExec (no JettonSwap actions).

Run: ./.venv/bin/python tools/dexcandles.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

if "_dex_candles(" in s:
    print("already in")
else:
    a = "def _ton_candles(pool: str, tf: str = \"15\", limit: int = 80, pages: int = 2) -> list:\n"
    assert s.count(a) == 1, "def: %d" % s.count(a)
    FN = '''def _dex_candles(pool: str, tf: str = "15", limit: int = 80) -> list:
    """Candles from pool transactions: TON in vs jettons out and back."""
    step = _SECS.get(tf, 900)
    buckets: dict = {}
    off = 0
    got = 0
    while got < limit * 4 and off < 400:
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
            if din.get("@type") == "jetton_transfer":
                jin = int(din.get("amount") or 0)
            vout = 0
            jout = 0
            for om in tx.get("out_msgs") or []:
                d = ((om.get("message_content") or {}).get("decoded") or {})
                if d.get("@type") == "jetton_transfer" and not jout:
                    jout = int(d.get("amount") or 0)
                if not vout and om.get("value"):
                    vout = int(om.get("value") or 0)
            p = 0.0
            if vin and jout:
                p = vin / jout
            elif jin and vout:
                p = vout / jin
            if p <= 0:
                continue
            b = ts - ts % step
            row = buckets.get(b)
            if row is None:
                buckets[b] = [p, p, p, p]
            else:
                if p > row[1]:
                    row[1] = p
                if p < row[2]:
                    row[2] = p
                row[3] = p
        off += 100
        got += len(txs)
        if len(txs) < 100:
            break
    out = []
    for b in sorted(buckets)[-limit:]:
        o, h, l, c = buckets[b]
        out.append({"t": b, "o": o, "h": h, "l": l, "c": c})
    return out


'''
    s = s.replace(a, FN + a)
    i = s.index("def _ton_candles(")
    j = s.index("\n    return out\n", i)
    s = s[:j] + "\n    if not out:\n        out = _dex_candles(pool, tf, limit)" + s[j:]
    io.open(P, "w", encoding="utf-8").write(s)
print("ok")
