#!/usr/bin/env python3
"""screen_positions: один источник цены, TTL кэша 120, больше потоков."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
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

sub('''            if hit and time.time() - hit[0] < 45:
                return spent, hit[1], hit[2]
            try:
                cur = 0.0
                try:
                    snap = TI.snapshot(p["mint"])
                    cur = snap.get("price") or 0
                except Exception:
                    cur = 0.0
                if not cur:
                    try:
                        _pt = Pos.current_price_ton(p)
                    except Exception:
                        _pt = 0.0
                    if _pt > 0 and _usd:
                        cur = _pt * _usd
                ent = float(p["entry_price"] or 0)
                if not ent:
                    ent = Pos.entry_price(p["spent_lamports"], p["amount_raw"],
                                          p["token_decimals"] or 9) or 0
                cur_ton = (cur / _usd) if _usd else 0
                if cur_ton and ent:
                    dd = (cur_ton - ent) / ent * 100''',
'''            if hit and time.time() - hit[0] < 120:
                return spent, hit[1], hit[2]
            try:
                cur_ton = float(Pos.current_price_ton(p) or 0)
                ent = float(p["entry_price"] or 0)
                if not ent:
                    ent = Pos.entry_price(p["spent_lamports"], p["amount_raw"],
                                          p["token_decimals"] or 9) or 0
                if cur_ton and ent:
                    dd = (cur_ton - ent) / ent * 100''',
"один источник цены")

sub('''        with ThreadPoolExecutor(6) as ex:
            return list(ex.map(one, _part))''',
'''        with ThreadPoolExecutor(8) as ex:
            return list(ex.map(one, _part))''',
"больше потоков")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
