P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


one("import io\nimport os\nimport threading", "import io\nimport json\nimport os\nimport threading")
one("_GAP = 1.0", "_GAP = 0.5")

HELP = '''
_CH_DIR = "data/charts_cache"
_TOUCH: list = []


def _ch_path(net: str, pool: str, tf: str) -> str:
    return os.path.join(_CH_DIR, "%s_%s_%s.json" % (net, pool, tf))


def _disk_get(net: str, pool: str, tf: str) -> tuple:
    p = _ch_path(net, pool, tf)
    try:
        age = time.time() - os.path.getmtime(p)
        if age > 21600:
            return [], 1e9
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
        return [x for x in d if isinstance(x, dict) and x.get("c")], age
    except Exception:
        return [], 1e9


def _disk_put(net: str, pool: str, tf: str, data: list) -> None:
    if len(data) < 12:
        return
    try:
        os.makedirs(_CH_DIR, exist_ok=True)
        p = _ch_path(net, pool, tf)
        with open(p + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(data[-120:], fh)
        os.replace(p + ".tmp", p)
    except Exception:
        pass


def _samples('''

one("def _samples(", HELP)

one("    data = []\n    forced = _FORCE.get(tf)",
    "    disk, _dage = _disk_get(net, pool, tf)\n"
    "    if disk and _dage < 60 and not fresh:\n"
    "        _CACHE[key] = (time.time(), disk)\n"
    "        return disk\n"
    "    data = []\n    forced = _FORCE.get(tf)")

one("    if not data:\n        return (hit[1] if hit and hit[1] else [])",
    "    if disk and len(disk) > len(data):\n        data = disk\n"
    "    if not data:\n        return (hit[1] if hit and hit[1] else [])")

one("    _CACHE[key] = (time.time(), data)\n    return data",
    "    _CACHE[key] = (time.time(), data)\n    _disk_put(net, pool, tf, data)\n    return data")

one('        _R2M[(net, out)] = mint',
    '        _R2M[(net, out)] = mint\n'
    '        if out not in _TOUCH:\n'
    '            _TOUCH.insert(0, out)\n'
    '            del _TOUCH[4:]')

one("        except Exception:\n            pass\n        time.sleep(12)",
    "        except Exception:\n            pass\n"
    "        try:\n"
    "            for _p in list(_TOUCH):\n"
    "                candles(_p, \"15\", 90, \"ton\")\n"
    "        except Exception:\n"
    "            pass\n"
    "        time.sleep(12)")

one("        d.line(pts, fill=accent_d, width=5, joint=\"curve\")\n"
    "        d.line(pts, fill=accent, width=2, joint=\"curve\")",
    "        if n >= 24:\n"
    "            d.line(pts, fill=accent_d, width=4, joint=\"curve\")\n"
    "            d.line(pts, fill=accent, width=2, joint=\"curve\")")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okdisk")
