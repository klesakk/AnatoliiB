P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("_TOUCH: list = []", "_TOUCH: list = []\n_INFLIGHT: set = set()")

one("def _disk_get(", '''def _bg_refresh(pool: str, tf: str, limit: int, net: str) -> None:
    k = (net, pool, tf)
    if k in _INFLIGHT:
        return
    _INFLIGHT.add(k)
    try:
        candles(pool, tf, limit, net, fresh=True)
    except Exception:
        pass
    finally:
        _INFLIGHT.discard(k)


def _disk_get(''')

one("    disk, _dage = _disk_get(net, pool, tf)\n"
    "    if disk and _dage < 60 and not fresh:\n"
    "        _CACHE[key] = (time.time(), disk)\n"
    "        return disk",
    "    disk, _dage = _disk_get(net, pool, tf)\n"
    "    if disk and not fresh:\n"
    "        _CACHE[key] = (time.time(), disk)\n"
    "        if _dage > 45:\n"
    "            threading.Thread(target=_bg_refresh, args=(pool, tf, limit, net),\n"
    "                               daemon=True).start()\n"
    "        return disk")

one('            for _p in list(_TOUCH):\n'
    '                candles(_p, "15", 90, "ton")',
    '            for _p in list(_TOUCH):\n'
    '                for _tf in ("5", "15", "60", "240", "D"):\n'
    '                    candles(_p, _tf, 90, "ton")')

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okfast")
