P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)


AX = '''
def _tlbl(t: int, tf: str) -> str:
    if tf in ("240", "D"):
        return time.strftime("%d.%m", time.gmtime(t + 10800))
    return time.strftime("%H:%M", time.gmtime(t + 10800))


def _xlabels(d, data, xs, y, tf) -> None:
    n = len(data)
    if n < 8:
        return
    k = max(1, n // 5)
    fnt = _f(11)
    for i2 in range(n - 1, -1, -k):
        t = int(data[i2].get("t") or 0)
        if not t:
            continue
        txt = _tlbl(t, tf)
        w = d.textlength(txt, font=fnt)
        x = min(max(xs[i2], 20 + w / 2), 896)
        d.text((x, y), txt, font=fnt, fill=(96, 108, 124), anchor="mm")


def _clean_cache(max_age: float = 86400) -> None:
    try:
        now = time.time()
        for f in os.listdir(_CH_DIR):
            p = os.path.join(_CH_DIR, f)
            if now - os.path.getmtime(p) > max_age:
                os.remove(p)
    except Exception:
        pass


def _densify('''

one("def _densify(", AX)

one("        for i2, c in enumerate(data):\n"
    "            cx = (left + i2 * step + off) if n >= 24 else (right - (n - 1 - i2) * step - step / 2)",
    "        xs = []\n"
    "        for i2, c in enumerate(data):\n"
    "            cx = (left + i2 * step + off) if n >= 24 else (right - (n - 1 - i2) * step - step / 2)\n"
    "            xs.append(cx)")

one("        if n >= 24:\n"
    "            d.line(pts, fill=accent_d, width=4, joint=\"curve\")\n"
    "            d.line(pts, fill=accent, width=2, joint=\"curve\")",
    "        if n >= 24:\n"
    "            d.line(pts, fill=accent_d, width=4, joint=\"curve\")\n"
    "            d.line(pts, fill=accent, width=2, joint=\"curve\")\n"
    "        _xlabels(d, data, xs, bot - 15, tf)")

one("        for i2, c in enumerate(cs):\n            cx = x1 - (_n - 1 - i2) * step",
    "        xs = []\n        for i2, c in enumerate(cs):\n            cx = x1 - (_n - 1 - i2) * step\n            xs.append(cx)")

one("        d.line([x0, y1, x1, y1], fill=\"#1b2230\")\n    elif _a > 0 and _b > 0:",
    "        _xlabels(d, cs, xs, y1 - 14, tf)\n"
    "        d.line([x0, y1, x1, y1], fill=\"#1b2230\")\n    elif _a > 0 and _b > 0:")

one('                for _tf in ("5", "15", "60", "240"):',
    '                for _tf in ("1", "5", "15", "60", "240", "D"):')

one("        try:\n            for _p in list(_TOUCH):",
    "        try:\n            _clean_cache()\n        except Exception:\n            pass\n"
    "        try:\n            for _p in list(_TOUCH):")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("okaxis")
