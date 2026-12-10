#!/usr/bin/env python3
"""Scale-correct DeDust quote: reserves only, fee from the pool, 18-dec body scale."""
import pathlib, subprocess

p = pathlib.Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")

OLD = '''def _dd_quote(pool: str, in_mint: str, amount: int) -> int:
    """Expected output in 18-dec scale. estimate_swap_out, reserves as fallback."""
    amt = int(amount)
    try:
        st = _nums(run_get_args(pool, "estimate_swap_out", [_dd_asset(in_mint), amt]))
        if len(st) >= 3 and st[1] > 0:
            return int(st[1])
    except Exception:
        pass
    rt, rj = _dd_reserves(pool)
    if rt <= 0 or rj <= 0:
        raise SwapError("dedust: пустые резервы")
    if in_mint:
        amt = amt * NANO
        return int(rj * amt * 9900 // (rt * 10000 + amt * 9900))
    return int(rt * amt * 9900 // (rj * 10000 + amt * 9900))'''

NEW = '''_DD_DEC: dict = {}


def _dd_dec(mint: str) -> int:
    """Jetton decimals, 9 when unknown."""
    if not mint:
        return 9
    hit = _DD_DEC.get(mint)
    if hit and time.time() - hit[0] < 3600:
        return hit[1]
    d = 9
    try:
        d = int(token_meta(mint).get("decimals") or 9)
    except Exception:
        d = 9
    if not 0 <= d <= 18:
        d = 9
    _DD_DEC[mint] = (time.time(), d)
    return d


def _dd_fee(pool: str) -> int:
    """Trade fee in basis points from the pool, 25 by default."""
    try:
        f = _nums(run_get_args(pool, "get_trade_fee", []))
        if len(f) >= 2 and int(f[1]) > 0:
            return max(0, min(999, int(f[0]) * 10000 // int(f[1])))
    except Exception:
        pass
    return 25


def _dd_quote(pool: str, mint: str, in_mint: str, amount: int) -> int:
    """Output in 18-dec scale from pool reserves; V2 has no estimate getter."""
    rt, rj = _dd_reserves(pool)
    if rt <= 0 or rj <= 0:
        raise SwapError("dedust: пустые резервы")
    keep = 10000 - _dd_fee(pool)
    s_t = 10 ** (18 - 9)
    s_j = 10 ** (18 - _dd_dec(mint))
    r_t = rt * s_t
    r_j = rj * s_j
    amt = int(amount) * (s_j if in_mint else s_t)
    if in_mint:
        return int(r_t * amt * keep // (r_j * 10000 + amt * keep))
    return int(r_j * amt * keep // (r_t * 10000 + amt * keep))'''

assert s.count(OLD) == 1, s.count(OLD)
s = s.replace(OLD, NEW, 1)

for old, new, tag in (
        ('out = _dd_quote(pool, "", nano)', 'out = _dd_quote(pool, mint, "", nano)', "buy call"),
        ('out = _dd_quote(pool, mint, amt)', 'out = _dd_quote(pool, mint, mint, amt)', "sell call")):
    assert s.count(old) == 1, (tag, s.count(old))
    s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
subprocess.run(["./.venv/bin/python", "-m", "py_compile", "services/ton_trading.py"], check=True)

q = pathlib.Path("tools/probe_dedust.py")
t = q.read_text(encoding="utf-8")
t = t.replace('TT._dd_quote(pool, "", NANO)', 'TT._dd_quote(pool, MINT, "", NANO)')
q.write_text(t, encoding="utf-8")
print("py_compile ok")
