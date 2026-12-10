#!/usr/bin/env python3
"""Route dedust before ston.fi on buy and before the curve fallback on sell."""
import pathlib, subprocess

PY = "./.venv/bin/python"


def run(path, pairs):
    p = pathlib.Path(path)
    src = p.read_text(encoding="utf-8")
    for old, new, tag in pairs:
        if new in src:
            print("уже есть:", tag)
            continue
        n = src.count(old)
        assert n == 1, "якорь %s: count=%d" % (tag, n)
        src = src.replace(old, new, 1)
        print("вставлено:", tag)
    p.write_text(src, encoding="utf-8")
    subprocess.run([PY, "-m", "py_compile", path], check=True)


run("services/ton_trading.py", [
    ('''    try:
        q = quote_buy(mint, nano, slip_bps, quick)
    except SwapError as _e:''',
     '''    if _venue(mint) == "dedust":
        try:
            return buy_dedust(conn, cfg, wallet_id, mint, nano, slip_bps, quick)
        except SwapError as _dd:
            if "нет пула" not in str(_dd):
                raise
    try:
        q = quote_buy(mint, nano, slip_bps, quick)
    except SwapError as _e:''', "buy: dedust first"),

    ('''    if _v0 == "dex":
        return sell_dex(conn, cfg, wallet_id, mint, amount_raw, slip_bps)''',
     '''    if _v0 == "dex":
        return sell_dex(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    if _v0 == "dedust":
        return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)''',
     "sell: dedust by venue"),

    ('''    except Exception as _e:
        try:
            bonding_data(mint)
        except Exception:
            raise _e
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)''',
     '''    except Exception as _e:
        try:
            if dedust_pool(mint):
                return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
        except SwapError:
            raise
        except Exception:
            pass
        try:
            bonding_data(mint)
        except Exception:
            raise _e
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)''',
     "sell: dedust before curve"),
])

run("services/engines.py", [
    ('''            if _vn == "presale" or (_vn == "" and dex == "stonks-pump"):
                r = TT.buy_curve(c, cfg, w["id"], mint, amt, slip, quick=True)
            else:''',
     '''            if _vn == "presale" or (_vn == "" and dex == "stonks-pump"):
                r = TT.buy_curve(c, cfg, w["id"], mint, amt, slip, quick=True)
            elif _vn == "dedust":
                r = TT.buy_dedust(c, cfg, w["id"], mint, amt, slip, quick=True)
            else:''', "snipe: dedust branch"),
])
print("ok")
