import py_compile

P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def rep(name, a, b):
    global s
    n = s.count(a)
    assert n == 1, "%s: найдено %d вхождений (нужно 1)" % (name, n)
    s = s.replace(a, b)
    print("ok:", name)


rep("map+gate", '_MAP = {"5": ("minute", 5), "15": ("minute", 15), "60": ("hour", 1), "240": ("hour", 4)}',
'''_MAP = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15),
        "60": ("hour", 1), "240": ("hour", 4), "D": ("day", 1)}
_SUBS = {"60": [("15", 4)], "240": [("60", 4), ("15", 16)], "D": [("240", 6), ("60", 24)]}
_TRIM = 0.10

import threading as _th
_GL = _th.Lock()
_GT = [0.0]


def _gate():
    with _GL:
        w = _GT[0] + 2.5 - time.time()
        if w > 0:
            time.sleep(w)
        _GT[0] = time.time()


def _rng(vals, last=0.0):
    cl = sorted(float(v) for v in vals if v and float(v) > 0)
    if not cl:
        return 0.0, 1.0
    n = len(cl)
    k = int(n * _TRIM) if n >= 20 else 0
    core = cl[k:n - k] or cl
    lo, hi = core[0], core[-1]
    if last and float(last) > 0:
        lo = min(lo, float(last))
        hi = max(hi, float(last))
    return lo, hi''')

rep("fetch-retry",
    '        r = requests.get(BASE.format(net, pool, unit), params={"aggregate": agg, "limit": limit},\n'
    + ' ' * 25 + 'headers={"Accept": "application/json"}, timeout=10)',
    '        r = None\n'
    '        for _i in range(3):\n'
    '            _gate()\n'
    '            r = requests.get(BASE.format(net, pool, unit),\n'
    '                             params={"aggregate": agg, "limit": min(limit, 1000)},\n'
    '                             headers={"Accept": "application/json"}, timeout=10)\n'
    '            if r.status_code != 429:\n'
    '                break\n'
    '            time.sleep(1.5 * (_i + 1))')

rep("fetch-vol",
    'out.append({"o": float(x[1]), "h": float(x[2]), "l": float(x[3]), "c": float(x[4])})',
    'out.append({"o": float(x[1]), "h": float(x[2]), "l": float(x[3]), "c": float(x[4]),\n'
    + ' ' * 28 + '"v": float(x[5]) if len(x) > 5 else 0.0})')
rep("agg-vol",
    '"l": min(c["l"] for c in chunk), "c": chunk[-1]["c"]})',
    '"l": min(c["l"] for c in chunk), "c": chunk[-1]["c"],\n'
    + ' ' * 24 + '"v": sum((c.get("v") or 0) for c in chunk)})')

rep("ttl", '_t.time() - hit[0] < 45:', '_t.time() - hit[0] < 120:')
rep("fallback",
    '    if data and len(data) < 12 and tf in ("240", "D"):\n'
    '        _sub = "60" if tf == "240" else "240"\n'
    '        _k = 4 if tf == "240" else 6\n'
    '        try:\n'
    '            _b = _fetch(pool, _sub, limit * _k, net)\n'
    '            if _b:\n'
    '                data = _agg(_b, _k)[-limit:]\n'
    '        except Exception:\n'
    '            pass',
    '    if len(data) < limit // 2 and tf in _SUBS:\n'
    '        for _sub, _k in _SUBS[tf]:\n'
    '            try:\n'
    '                _b = _fetch(pool, _sub, min(limit * _k, 1000), net)\n'
    '                if _b:\n'
    '                    _b = _b[len(_b) % _k:]\n'
    '                    _g = _agg(_b, _k)[-limit:]\n'
    '                    if len(_g) > len(data):\n'
    '                        data = _g\n'
    '                if len(data) >= limit // 2:\n'
    '                    break\n'
    '            except Exception:\n'
    '                pass')
rep("cache-nonempty", '_CACHE[key] = (_t.time(), data)', 'if data:\n        _CACHE[key] = (_t.time(), data)')

a = '            r = requests.get("https://api.geckoterminal.com/api/v2/networks/%s/tokens/%s/pools" % (net, mint),'
rep("resolve-gate", a, '            _gate()\n' + a)

rep("png-trim", 'kk = max(1, int(len(data) * 0.03)) if len(data) >= 4 else 0',
    'kk = int(len(data) * _TRIM) if len(data) >= 20 else 0')
rep("png-last", 'lo = ls[kk] if len(ls) > 6 else ls[0]',
    'lo = ls[kk] if len(ls) > 6 else ls[0]\n    hi = max(hi, data[-1]["c"])\n    lo = min(lo, data[-1]["c"])')
rep("png-clamp", 'return bot - (v - lo) / span * (bot - top)',
    'return bot - max(0.0, min(1.0, (v - lo) / span)) * (bot - top)')

rep("pc-label", 'lbl = {"5": "5м", "15": "15м", "60": "1ч", "240": "6ч"}.get(tf, tf + "м")',
    'lbl = LABELS.get(tf, tf + "м")')
rep("pc-sparse", '_sparse = len(cs) < 8\n    _few = _sparse or _flat',
    '_sparse = len(cs) < 2\n    _few = _sparse')
rep("pc-scale",
    '\n        lo = min(min(vals), _a or min(vals))\n        hi = max(max(vals), _b or max(vals))\n',
    '\n        lo, hi = _rng(vals, _b)\n')

rep("pp-scale",
    '\n            lo = min(min(vals), _a or min(vals))\n            hi = max(max(vals), _b or max(vals))\n',
    '\n            lo, hi = _rng(vals, _b)\n')
rep("pp-flat", '_flat = (not vals) or (max(vals) - min(vals)) <= max(vals) * 0.0015',
    '_flat = len(vals) < 2')
rep("pp-two", 'if len(vals) > 2:', 'if len(vals) >= 2:')
rep("pp-candles",
    '            od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (62,))\n'
    '            od.line(pts, fill=acc + (255,), width=6, joint="curve")',
    '            _cd = [_z for _z in list(chart)[-90:]\n'
    '                   if isinstance(_z, dict) and float(_z.get("c") or 0) > 0]\n'
    '            if (not _flat) and len(_cd) >= 2:\n'
    '                _cst = (x1 - x0) / max(1, len(_cd) - 1)\n'
    '                _cbw = max(3, min(14, int(_cst * 0.62)))\n'
    '                for _ci, _cc in enumerate(_cd):\n'
    '                    _cl = float(_cc["c"])\n'
    '                    _co = float(_cc.get("o") or _cl)\n'
    '                    _ch = float(_cc.get("h") or max(_co, _cl))\n'
    '                    _cw = float(_cc.get("l") or min(_co, _cl))\n'
    '                    _ccol = (46, 204, 113, 255) if _cl >= _co else (231, 76, 60, 255)\n'
    '                    _ccx = x0 + _ci * _cst\n'
    '                    od.line([_ccx, _y(_ch), _ccx, _y(_cw)], fill=_ccol, width=2)\n'
    '                    _ct, _cb = _y(max(_co, _cl)), _y(min(_co, _cl))\n'
    '                    if _cb - _ct < 2:\n'
    '                        _cb = _ct + 2\n'
    '                    od.rectangle([_ccx - _cbw / 2, _ct, _ccx + _cbw / 2, _cb], fill=_ccol)\n'
    '            else:\n'
    '                od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (62,))\n'
    '                od.line(pts, fill=acc + (255,), width=6, joint="curve")')

open(P, "w", encoding="utf-8").write(s)
py_compile.compile(P, doraise=True)
print("PATCH OK")
