import py_compile

P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def rep(name, a, b):
    global s
    n = s.count(a)
    assert n == 1, "%s: найдено %d вхождений (нужно 1)" % (name, n)
    s = s.replace(a, b)
    print("ok:", name)


rep("to_px", "def _rng(vals, last=0.0):",
'''def _to_px(cs, ref):
    """Свечи Gecko в USD, а вход/цена позиции в TON: приводим ряд к масштабу ref."""
    try:
        ref = float(ref or 0)
        d = [x for x in cs if isinstance(x, dict) and float(x.get("c") or 0) > 0]
        if ref <= 0 or not d or len(d) != len(cs):
            return cs
        k = ref / float(d[-1]["c"])
        if not (0.2 < k < 5):
            return cs
        out = []
        for x in d:
            c = float(x["c"])
            out.append({"o": float(x.get("o") or c) * k, "h": float(x.get("h") or c) * k,
                        "l": float(x.get("l") or c) * k, "c": c * k, "v": x.get("v") or 0})
        return out
    except Exception:
        return cs


def _rng(vals, last=0.0):''')

rep("pc-px",
    'cs = [x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")]',
    'cs = _to_px([x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")], cur)')
rep("pp-px",
    '    if isinstance(chart, (list, tuple)) and len(chart) > 1:\n        vals = []',
    '    if isinstance(chart, (list, tuple)) and len(chart) > 1:\n        chart = _to_px(list(chart), price_px)\n        vals = []')
rep("retries", 'for _i in range(3):', 'for _i in range(5):')
rep("sleep", 'time.sleep(1.5 * (_i + 1))', 'time.sleep(2.0 * (_i + 1))')

open(P, "w", encoding="utf-8").write(s)
py_compile.compile(P, doraise=True)
print("PATCH2 OK")
