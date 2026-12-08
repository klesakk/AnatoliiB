#!/usr/bin/env python3
"""quick: один пул в симуляции, без отладочного запроса баланса."""
import pathlib, subprocess

P = pathlib.Path("services/ton_trading.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

def sub(old, new, tag):
    global src
    if new in src:
        print("уже есть:", tag); return
    n = src.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new, 1)
    print("вставлено:", tag)

sub('def _sim_best(offer, ask, units, slip_bps, fee_bps=None, mint=""):\n    pools = _pools(mint)[:4]',
    'def _sim_best(offer, ask, units, slip_bps, fee_bps=None, mint="", limit=4):\n    pools = _pools(mint)[:limit]',
    "лимит пулов")

sub('def quote_buy(mint, nano, slip_bps=SLIP_BPS):',
    'def quote_buy(mint, nano, slip_bps=SLIP_BPS, quick=False):', "параметр quick")

sub('    d = _sim_best(TON_ASSET, mint, nano, slip, 0, mint)',
    '    d = _sim_best(TON_ASSET, mint, nano, slip, 0, mint, 1 if quick else 4)', "один пул при quick")

sub('    q = quote_buy(mint, nano, slip_bps)',
    '    q = quote_buy(mint, nano, slip_bps, quick)', "передача quick")

sub('''    base = _bal_retry(row["address"], mint)
    if os.environ.get("TT_DEBUG"):
        print("dbg base=%d value=%d ver=%s" % (base, int(q["value"]), q.get("ver")), flush=True)''',
'''    base = 0
    if os.environ.get("TT_DEBUG"):
        base = _bal_retry(row["address"], mint, 1 if quick else 3)
        print("dbg base=%d value=%d ver=%s" % (base, int(q["value"]), q.get("ver")), flush=True)''',
"баланс только в отладке")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
