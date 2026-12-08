import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
i = s.index("def _ops_of(mint: str) -> frozenset:")
j = s.index("\n\ndef _is_curve(", i)
old = s[i:j]
assert "for t in ((resp.json()" in old, "shape"
new = '''def _ops_of(mint: str) -> frozenset:
    """Curve ops seen on the jetton master; empty when unknown or not a curve."""
    hit = _CURVE_MEM.get(mint)
    if hit is not None:
        return hit
    ops = set()
    r = _raw(mint)
    ok = False
    if r:
        for _a in range(3):
            try:
                resp = requests.get("https://toncenter.com/api/v3/transactions",
                                    params={"account": r, "limit": 12, "include_msg_body": "true"},
                                    timeout=8)
            except Exception:
                time.sleep(1.0)
                continue
            if resp.status_code == 429:
                time.sleep(1.2 * (_a + 1))
                continue
            if resp.status_code != 200:
                break
            ok = True
            for t in (resp.json() or {}).get("transactions") or []:
                b = ((t.get("in_msg") or {}).get("message_content") or {}).get("body") or ""
                if not b:
                    continue
                try:
                    import base64
                    from pytoniq_core import Cell
                    c = Cell.one_from_boc(base64.b64decode(b + "=" * (-len(b) % 4)))
                except Exception:
                    continue
                s0 = c.begin_parse()
                if s0.remaining_bits >= 32:
                    op = s0.load_uint(32)
                    if op in (DEX_BUY, DEX_SELL, CURVE_BUY, CURVE_SELL):
                        ops.add(op)
            break
    res = frozenset(ops)
    if ok or not r:
        if len(_CURVE_MEM) > 2000:
            _CURVE_MEM.clear()
        _CURVE_MEM[mint] = res
    return res'''
s = s[:i] + new + s[j:]
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
