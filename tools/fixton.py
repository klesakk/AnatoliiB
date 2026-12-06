P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one('_CH_DIR = "data/charts_cache"', '_CH_DIR = "data/charts_cache2"')

RATE = '''_RATE = [0.0, 0.0]


def _tonusd() -> float:
    if _RATE[0] and time.time() - _RATE[0] < 120:
        return _RATE[1]
    try:
        r = requests.get("https://tonapi.io/v2/rates",
                         params={"tokens": "ton", "currencies": "usd"}, timeout=8)
        if r.status_code == 200:
            d = (r.json() or {}).get("rates") or {}
            v = float((((d.get("TON") or d.get("ton") or {}).get("prices") or {})
                       .get("USD")) or 0)
            if v > 0:
                _RATE[0] = time.time()
                _RATE[1] = v
                return v
    except Exception:
        pass
    return _RATE[1] or 0.0


def _fetch('''

one("def _fetch(", RATE)

one("            if out:\n                return out",
    "            if out and net == \"ton\":\n"
    "                _r = _tonusd()\n"
    "                if _r > 0:\n"
    "                    for c in out:\n"
    "                        c[\"o\"] /= _r\n"
    "                        c[\"h\"] /= _r\n"
    "                        c[\"l\"] /= _r\n"
    "                        c[\"c\"] /= _r\n"
    "            if out:\n                return out")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okton")
