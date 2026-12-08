#!/usr/bin/env python3
"""is_curve: не кэшировать False при сетевом сбое; sell: откат на кривую."""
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

sub('''    try:
        bonding_data(mint)
        ok = True
    except Exception:
        ok = False
    _CURVE_C[mint] = (time.time(), ok)
    return ok''',
'''    try:
        bonding_data(mint)
    except SwapError:
        _CURVE_C[mint] = (time.time(), False)
        return False
    except Exception:
        return bool(hit and hit[1])
    _CURVE_C[mint] = (time.time(), True)
    return True''',
"is_curve без ложного кэша")

sub('''    q = quote_sell(mint, amount_raw, slip_bps)
    try:
        have = int(ton.balance(row["address"]) * NANO)''',
'''    try:
        q = quote_sell(mint, amount_raw, slip_bps)
    except Exception as _e:
        try:
            bonding_data(mint)
        except Exception:
            raise _e
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    try:
        have = int(ton.balance(row["address"]) * NANO)''',
"откат на кривую при продаже")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
