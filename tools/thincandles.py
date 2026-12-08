import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = '''def _dex_candles(pool: str, tf: str = "15", limit: int = 80) -> list:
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
assert s.count(a) == 1, ("a", s.count(a))
b = '''def _dex_candles(pool: str, tf: str = "15", limit: int = 80) -> list:
    """Real candles by timeframe step; falls back to a finer step when thin."""
    trades = _dex_trades(pool)
    if not trades:
        return []
    step = _SECS.get(tf, 900)
    k = _tonusd() or 1.0

    def _mk(st: int) -> list:
        buckets: dict = {}
        for ts, p, v in trades:
            b = ts - ts % st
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
        return out

    out = _mk(step)
    if len(out) < 12 and step > 60:
        for st2 in (max(60, step // 5), 60):
            if st2 < step:
                alt = _mk(st2)
                if len(alt) > len(out):
                    out = alt
                    step = st2
                if len(out) >= 12:
                    break
    return out[-limit:]
'''
s = s.replace(a, b, 1)
a2 = "        bw = max(2.0, min(step * 0.5, 16))\n"
assert s.count(a2) == 2, ("a2", s.count(a2))
s = s.replace(a2, "        bw = max(2.0, min(step * 0.7, 46 if n < 16 else 16))\n")
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
