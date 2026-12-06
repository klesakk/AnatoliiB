P = "services/chart.py"
s = open(P, encoding="utf-8").read()
tail = s[-400:]
assert "def new_wallet_png(" in s and "return path" in tail, "tail mismatch"

ADD = '''

_WARM_ON = [False]


def _db_path() -> str:
    p = os.environ.get("DB_PATH", "")
    if p:
        return p
    try:
        import config as _cfg
        return _cfg.load().db_path
    except BaseException:
        return "data/bot.db"


def _live_pools() -> list:
    import json
    import sqlite3
    out = []
    try:
        c = sqlite3.connect(_db_path(), timeout=5)
        c.row_factory = sqlite3.Row
        rows = c.execute("SELECT mint, ex FROM positions WHERE status = 'open'"
                         " ORDER BY id DESC LIMIT 8").fetchall()
        c.close()
    except Exception:
        return out
    for r in rows:
        p = ""
        try:
            p = (json.loads(r["ex"] or "{}") or {}).get("pair") or ""
        except Exception:
            p = ""
        if not p:
            try:
                p = resolve(r["mint"], "ton")
            except Exception:
                p = ""
        if p:
            out.append(p)
    return out


def _warm_loop() -> None:
    time.sleep(4)
    while True:
        try:
            for _p in _live_pools():
                for _tf in ("5", "15", "60", "240"):
                    try:
                        candles(_p, _tf, 90, "ton")
                    except Exception:
                        pass
        except Exception:
            pass
        time.sleep(12)


def _start_warm() -> None:
    if _WARM_ON[0]:
        return
    _WARM_ON[0] = True
    threading.Thread(target=_warm_loop, daemon=True, name="chart-warm").start()


_start_warm()
'''

open(P, "w", encoding="utf-8").write(s.rstrip("\n") + "\n" + ADD)
import py_compile
py_compile.compile(P, doraise=True)
print("okwarm")
