#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
import sys

P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def u(t):
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), t)


def swap(name, stop, new):
    global s
    i = s.index("def %s(" % name)
    j = s.index(stop, i)
    s = s[:i] + u(new).strip("\n") + "\n\n" + s[j:].lstrip("\n")


def one(a, b):
    global s
    a = u(a)
    assert s.count(a) == 1, "anchor %r x%d" % (a[:40], s.count(a))
    s = s.replace(a, u(b))


one("import io\nimport os\nimport time\nimport requests",
    "import io\nimport os\nimport threading\nimport time\nimport requests")

DATA = r'''
def _band(data: list) -> tuple:
    hs = sorted(float(c.get("h") or c["c"]) for c in data)
    ls = sorted(float(c.get("l") or c["c"]) for c in data)
    n = len(data)
    k = max(1, int(n * 0.06)) if n >= 8 else 0
    hi = hs[-1 - k] if k else hs[-1]
    lo = ls[k] if k else ls[0]
    last = float(data[-1]["c"])
    if last > hi:
        hi = last
    if last < lo:
        lo = last
    if hi <= lo:
        mid = (hi + lo) / 2.0
        pad = abs(mid) * 0.02 or abs(hi) * 0.02 or 1e-12
        hi, lo = mid + pad, mid - pad
    else:
        pad = (hi - lo) * 0.08
        hi += pad
        lo -= pad
    return hi, lo


_G_LOCK = threading.Lock()
_G_LAST = [0.0]
_G_GAP = 2.5


def _gget(url: str, params=None, timeout: int = 10):
    hdr = {"Accept": "application/json"}
    with _G_LOCK:
        wait = _G_GAP - (time.time() - _G_LAST[0])
        if wait > 0:
            time.sleep(wait)
        _G_LAST[0] = time.time()
    return requests.get(url, params=params, headers=hdr, timeout=timeout)


def _ton_candles(pool: str, tf: str = "15", limit: int = 80) -> list:
    ev = []
    before = None
    for _pg in range(5):
        try:
            prm = {"limit": 100}
            if before:
                prm["before_lt"] = before
            r = requests.get("https://tonapi.io/v2/accounts/%s/events" % pool,
                             params=prm, timeout=12)
            if r.status_code != 200:
                break
            chunk = (r.json() or {}).get("events") or []
        except Exception:
            break
        if not chunk:
            break
        ev += chunk
        try:
            before = int(chunk[-1].get("event_id") or 0)
        except Exception:
            before = 0
        if not before or len(chunk) < 100:
            break
        time.sleep(0.25)
    step = _SECS.get(tf, 900)
    buckets: dict = {}
    for e in ev:
        ts = int(e.get("timestamp") or 0)
        if not ts:
            continue
        for a in e.get("actions") or []:
            js = a.get("JettonSwap")
            if not js:
                continue
            tin = int(js.get("ton_in") or 0)
            tout = int(js.get("ton_out") or 0)
            ain = int(js.get("amount_in") or 0)
            aout = int(js.get("amount_out") or 0)
            p = tin / aout if (tin and aout) else (tout / ain if (tout and ain) else 0.0)
            if p <= 0:
                continue
            b = ts - ts % step
            row = buckets.get(b)
            if row is None:
                buckets[b] = [p, p, p, p]
            else:
                if p > row[1]:
                    row[1] = p
                if p < row[2]:
                    row[2] = p
                row[3] = p
    out = []
    for b in sorted(buckets)[-limit:]:
        o, h, l, c = buckets[b]
        out.append({"o": o, "h": h, "l": l, "c": c})
    return out


_MAP = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15),
        "60": ("hour", 1), "240": ("hour", 4), "D": ("day", 1)}
_SUB_TF = {"5": "1", "15": "5", "60": "15", "240": "60", "D": "240"}
_SUB_K = {"5": 5, "15": 3, "60": 4, "240": 4, "D": 6}
_MIN_OK = 12


def _fetch(pool: str, tf: str = "15", limit: int = 80, net: str = "solana",
           tries: int = 2) -> list:
    unit, agg = _MAP.get(tf) or _MAP["15"]
    url = BASE.format(net, pool, unit)
    for i in range(tries):
        try:
            r = _gget(url, {"aggregate": agg, "limit": limit})
            if r.status_code == 429:
                time.sleep(2.0 * (i + 1))
                continue
            if r.status_code != 200:
                break
            rows = (((r.json() or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list") or []
            out = []
            for x in reversed(rows):
                if len(x) > 4:
                    out.append({"o": float(x[1]), "h": float(x[2]),
                                "l": float(x[3]), "c": float(x[4])})
            if out:
                return out
        except Exception:
            time.sleep(1.0)
    if net == "ton":
        return _ton_candles(pool, tf, limit)
    return []

_CACHE = {}


def candles(pool: str, tf: str = "15", limit: int = 80, net: str = "solana",
            fresh: bool = False) -> list:
    key = (net, pool, tf, limit)
    hit = _CACHE.get(key)
    if hit and not fresh and time.time() - hit[0] < 120:
        return hit[1]
    data = _fetch(pool, tf, limit, net)
    if len(data) < _MIN_OK:
        sub = _SUB_TF.get(tf)
        k = _SUB_K.get(tf, 0)
        if sub and k:
            base = _fetch(pool, sub, min(limit * k, 900), net)
            if base:
                agg = _agg(base, k)[-limit:]
                if len(agg) > len(data):
                    data = agg
    if len(data) < 4 and net == "ton":
        base = _ton_candles(pool, "1", 500)
        k = max(1, int(_SECS.get(tf, 900) / 60))
        if base:
            agg = _agg(base, k)[-limit:] if k > 1 else base[-limit:]
            if len(agg) > len(data):
                data = agg
    if not data:
        return (hit[1] if hit and hit[1] else [])
    _CACHE[key] = (time.time(), data)
    return data
'''

POS = r'''
def pos_chart(data, entry: float, cur: float, sym: str, tf: str = "15", pnl: float = 0.0,
              spent: float = 0.0, worth: float = 0.0, w: int = 1000, h: int = 1180,
              sig: str = "",
              info: dict = None, tz: int = 180, tokens: float = 0.0) -> str:
    import os
    from PIL import ImageDraw, ImageFilter
    os.makedirs("data/charts", exist_ok=True)
    acc = (46, 204, 113) if pnl >= 0 else (231, 76, 60)
    soft = (124, 136, 152)
    white = (240, 244, 250)
    img = Image.new("RGB", (w, h), "#080b10")
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-240, -300, w + 240, 300], fill=tuple(int(c * 0.30) for c in acc))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(170)), 0.55)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 7, h], fill=acc)
    d.rectangle([0, 0, w, 108], fill="#0b1119")

    _px = _pxf
    head = ("%s/TON" % (sym or "?"))[:20]
    lbl = {"1": "1\u043c", "5": "5\u043c", "15": "15\u043c", "60": "1\u0447",
           "240": "6\u0447", "D": "1\u0434"}.get(tf, tf + "\u043c")
    d.text((40, 22), head, font=_f(40, True), fill=white)
    tw = d.textlength(head, font=_f(40, True))
    d.rounded_rectangle([40 + tw + 14, 30, 40 + tw + 34 + d.textlength(lbl, font=_f(19, True)), 64],
                        radius=8, fill="#16202c")
    d.text((40 + tw + 24, 33), lbl, font=_f(19, True), fill=soft)
    d.ellipse([40, 78, 50, 88], fill=acc)
    d.text((58, 70), "LIVE", font=_f(15, True), fill=acc)
    d.text((w - 40, 22), "%+.2f%%" % pnl, font=_f(46, True), fill=acc, anchor="ra")
    d.text((w - 40, 70), "\u043f\u043e\u0442\u0440\u0430\u0447\u0435\u043d\u043e %.4f \u00b7 \u0441\u0435\u0439\u0447\u0430\u0441 %.4f TON" % (spent, worth),
           font=_f(17), fill=soft, anchor="ra")
    if tokens:
        d.text((w - 40, 92), "\u0432 \u043f\u043e\u0437\u0438\u0446\u0438\u0438 %s" % _num(tokens),
               font=_f(16, True), fill=(206, 218, 232), anchor="ra")

    cs = [x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")]
    _a = float(entry or 0)
    _b = float(cur or 0)
    if not _a and cs:
        _a = float(cs[0]["c"] or 0)
    if not _b and cs:
        _b = float(cs[-1]["c"] or 0)
    x0, x1, y0, y1 = 44, 900, 152, 860
    if len(cs) >= 2:
        hi, lo = _band(cs)
        _sp = hi - lo
        for _v in (_a, _b):
            if _v <= 0 or lo <= _v <= hi:
                continue
            if _v > hi and _v - hi <= _sp * 0.40:
                hi = _v + _sp * 0.04
            elif _v < lo and lo - _v <= _sp * 0.40:
                lo = _v - _sp * 0.04

        def _y(v):
            t = (float(v) - lo) / ((hi - lo) or 1.0)
            return y1 - max(0.0, min(1.0, t)) * (y1 - y0)
        for k in range(5):
            gy = y0 + (y1 - y0) * k / 4
            for gx in range(x0, x1, 16):
                d.line([gx, gy, gx + 9, gy], fill="#161e29", width=1)
            d.text((x1 + 26, gy - 8), _px(hi - (hi - lo) * k / 4), font=_f(15), fill=(96, 108, 124))
        step = (x1 - x0) / max(1, len(cs) - 1)
        bw = max(2, min(11, int(step * 0.62)))
        for i2, c in enumerate(cs):
            cx = x0 + i2 * step
            o_ = float(c.get("o") or c["c"])
            cl = float(c["c"])
            h_ = float(c.get("h") or cl)
            l_ = float(c.get("l") or cl)
            col = (46, 204, 113) if cl >= o_ else (231, 76, 60)
            d.line([cx, _y(h_), cx, _y(l_)], fill=col, width=2)
            top, bot = _y(max(o_, cl)), _y(min(o_, cl))
            if bot - top < 2:
                bot = top + 2
            d.rectangle([cx - bw / 2, top, cx + bw / 2, bot], fill=col)
        if _a > 0:
            if lo <= _a <= hi:
                ey = _y(_a)
                for gx in range(x0, x1, 16):
                    d.line([gx, ey, gx + 8, ey], fill=(255, 255, 255, 160), width=2)
                d.text((x0 + 6, ey - 19), "\u0432\u0445\u043e\u0434", font=_f(15, True), fill=white, anchor="la")
            else:
                el = ("\u0432\u0445\u043e\u0434 %.8f \u2191" if _a > hi else "\u0432\u0445\u043e\u0434 %.8f \u2193") % _a
                _ew = d.textlength(el, font=_f(14, True)) + 18
                d.rounded_rectangle([x0, y0 - 26, x0 + _ew, y0 - 3], radius=6, fill="#101821")
                d.text((x0 + 9, y0 - 23), el, font=_f(14, True), fill=white)
        if _b > 0:
            py = _y(_b)
            l2 = _px(_b)
            t2 = d.textlength(l2, font=_f(17, True))
            d.rounded_rectangle([x1 - t2 - 22, py - 14, x1 - 6, py + 14], radius=6, fill=acc)
            d.text((x1 - t2 - 16, py - 11), l2, font=_f(17, True), fill=(8, 11, 16))
        d.line([x0, y1, x1, y1], fill="#1b2230")
    elif _a > 0 and _b > 0:
        hi = max(_a, _b)
        lo = min(_a, _b)
        if hi - lo <= (hi or 1.0) * 0.004:
            _p = (hi or 1.0) * 0.01
            hi += _p
            lo -= _p
        pad = (hi - lo) * 0.25
        hi += pad
        lo -= pad

        def _y(v):
            t = (float(v) - lo) / ((hi - lo) or 1.0)
            return y1 - max(0.0, min(1.0, t)) * (y1 - y0)
        for k in range(5):
            gy = y0 + (y1 - y0) * k / 4
            for gx in range(x0, x1, 16):
                d.line([gx, gy, gx + 9, gy], fill="#161e29", width=1)
            d.text((x1 + 26, gy - 8), _px(hi - (hi - lo) * k / 4), font=_f(15), fill=(96, 108, 124))
        _py0 = _y(_a)
        _py1 = _y(_b)
        d.line([x0, _py0, x1, _py1], fill=acc, width=4)
        d.ellipse([x1 - 7, _py1 - 7, x1 + 7, _py1 + 7], outline=acc, width=3)
        for gx in range(x0, x1, 16):
            d.line([gx, _py0, gx + 8, _py0], fill=(255, 255, 255, 160), width=2)
        d.text((x0 + 6, _py0 - 19), "\u0432\u0445\u043e\u0434", font=_f(15, True), fill=white, anchor="la")
        l2 = _px(_b)
        t2 = d.textlength(l2, font=_f(17, True))
        d.rounded_rectangle([x1 - t2 - 22, _py1 - 14, x1 - 6, _py1 + 14], radius=6, fill=acc)
        d.text((x1 - t2 - 16, _py1 - 11), l2, font=_f(17, True), fill=(8, 11, 16))
        d.text((x0 + 12, y0 + 12), "\u043c\u0430\u043b\u043e \u0434\u0430\u043d\u043d\u044b\u0445 \u00b7 \u0441\u0432\u0435\u0447\u0438 \u0441\u043e\u0431\u0438\u0440\u0430\u044e\u0442\u0441\u044f",
               font=_f(16), fill=soft)
        d.line([x0, y1, x1, y1], fill="#1b2230")
    else:
        d.text((w / 2, 380), "\u043d\u0435\u0442 \u0434\u0430\u043d\u043d\u044b\u0445 \u043f\u043e \u0441\u0432\u0435\u0447\u0430\u043c", font=_f(24), fill=soft, anchor="mm")

    inf = info or {}

    def _kf(v):
        v = float(v or 0)
        if v >= 1e9:
            return "%.1fB" % (v / 1e9)
        if v >= 1e6:
            return "%.1fM" % (v / 1e6)
        if v >= 1e3:
            return "%.1fK" % (v / 1e3)
        return "%.0f" % v
    _gr = (110, 122, 138)
    _wt = (198, 208, 220)

    def _row(y, items):
        x = 56
        for _i, (_t, _c) in enumerate(items):
            d.text((x, y), _t, font=_f(19), fill=_c)
            x += d.textlength(_t, font=_f(19))
            if _i < len(items) - 1:
                d.text((x + 7, y), "\u00b7", font=_f(19), fill=_gr)
                x += 21

    _a = []
    if inf.get("liq_ton"):
        if inf.get("tax"):
            _a.append(("\u043d\u0430\u043b\u043e\u0433 %d%%" % int(inf["tax"] / 100), (231, 76, 60)))
        else:
            _a.append(("\u043d\u0430\u043b\u043e\u0433 0%", (46, 204, 113)))
        _a.append(("\u043b\u0438\u043a\u0432 %.3f TON" % float(inf["liq_ton"]), _wt))
    else:
        _a.append(("\u0432\u043d\u0435 \u043a\u0440\u0438\u0432\u043e\u0439", _gr))
    if inf.get("mcap"):
        _a.append(("MC $" + _kf(inf["mcap"]), _wt))
    if inf.get("vol24"):
        _a.append(("\u043e\u0431\u044a\u0451\u043c $" + _kf(inf["vol24"]), _wt))
    _row(918, _a)

    _b = []
    if inf.get("out25") or inf.get("out50") or inf.get("out100"):
        _b.append(("\u0432\u044b\u0445\u043e\u0434 25/50/100%%: %.4f / %.4f / %.4f TON" % (
            float(inf.get("out25") or 0), float(inf.get("out50") or 0),
            float(inf.get("out100") or 0)), _wt))
    if inf.get("holders"):
        _b.append(("{:,}".format(int(inf["holders"])).replace(",", " ") + " \u0445\u043e\u043b\u0434.", _gr))
    if inf.get("dur"):
        _b.append(("\u0434\u0435\u0440\u0436\u0443 " + inf["dur"], _gr))
    if _b:
        _row(954, _b)
    if inf.get("bar"):
        bf = _f(24, True)
        d.text((56, 992), inf["bar"], font=bf, fill=(200, 210, 222))
        d.text((56 + d.textlength(inf["bar"], font=bf) + 16, 992),
               "%d%%" % int(inf.get("rng") or 0), font=_f(22, True), fill=acc)
        d.text((56, 1028), "\u25b2 \u0432\u0445\u043e\u0434 \u00b7 \u25cf \u0446\u0435\u043d\u0430", font=_f(17), fill=(132, 144, 160))
    d.text((56, 1062), "0% \u043a\u043e\u043c\u0438\u0441\u0441\u0438\u0438 \u043d\u0430 \u0432\u0445\u043e\u0434", font=_f(30, True), fill=acc)
    d.text((56, 1100), "\u0432\u0445\u043e\u0434 \u0432 \u043e\u0434\u0438\u043d \u0442\u0430\u043f \u00b7 t.me/pumprdr_bot", font=_f(19), fill=white)
    tag = sig if sig.startswith("ton:") else ("ton:" + sig)
    d.text((56, 1136), (tag[:24] + "\u2026") if tag else "ton", font=_f(15), fill=(108, 120, 136))
    d.text((w - 56, 1134), "PumpRadar", font=_f(22, True), fill=acc, anchor="ra")
    os.makedirs("data/charts", exist_ok=True)
    path = os.path.join("data/charts", "exit_%s_%d.jpg" % ((sym or "x").replace("/", "_"), int(time.time() * 1000)))
    img.save(path)
    return path
'''

PNGF = r'''
def png(data: list, mint: str, tf: str, meta: dict | None = None, w: int = 1000, h: int = 620) -> str:
    if not data:
        return ""
    meta = meta or {}
    up = bool(meta.get("chg_up", True))
    accent, accent_d = (232, 192, 122), (118, 96, 54)
    green, red = (74, 222, 128), (248, 113, 113)
    gray, dim, white = (128, 140, 155), (72, 82, 96), (236, 241, 247)

    img = _grad(w, h, (7, 10, 15), (16, 22, 31))
    glow = Image.new("RGB", (w, h), (7, 10, 15))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-w * 0.15, h * 0.05, w * 1.15, h * 1.25], fill=(17, 44, 52))
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img = Image.blend(img, glow, 0.5)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 20, outline=(28, 36, 48))

    d.text((26, 14), str(meta.get("sym") or "?"), font=_f(34, True), fill=white)
    d.text((26, 60), "%s \u00b7 USD" % (meta.get("net") or "TON"), font=_f(12), fill=dim)

    chg = str(meta.get("chg") or "")
    if chg:
        f = _f(23, True)
        tw = d.textlength(chg, font=f) + 28
        d.rounded_rectangle([w - 26 - tw, 18, w - 26, 60], 11,
                            fill=(18, 44, 30) if up else (52, 24, 26))
        d.text((w - 26 - tw / 2, 39), chg, font=f, anchor="mm", fill=green if up else red)

    cols = [("FDV", meta.get("fdv")), ("LIQ", meta.get("liq")), ("VOL", meta.get("vol")),
            ("TXNS", meta.get("txns")), ("1H", meta.get("h1")), ("6H", meta.get("h6"))]
    cw2 = (w - 52) / len(cols)
    for i3, (name, val) in enumerate(cols):
        bx = 26 + i3 * cw2
        if i3:
            d.line([(bx - 13, 76), (bx - 13, 102)], fill=(30, 38, 50))
        d.text((bx, 76), name, font=_f(9), fill=dim)
        d.text((bx, 87), str(val or "0"), font=_f(14, True), fill=white)

    d.line([(26, 110), (w - 26, 110)], fill=(26, 34, 45))

    tx = 26
    for key, label in LABELS.items():
        fnt = _f(14, key == tf)
        tw = d.textlength(label, font=fnt)
        d.text((tx, 124), label, font=fnt, fill=white if key == tf else dim)
        if key == tf:
            d.rounded_rectangle([tx, 145, tx + tw, 147], 1, fill=accent)
        tx += tw + 20

    left, right = 20, w - 84
    top, volh = 166, 62
    bot = h - 46 - volh
    n = len(data)
    hi, lo = _band(data)
    span = (hi - lo) or 1.0

    def y(v):
        t = (float(v) - lo) / span
        return bot - max(0.0, min(1.0, t)) * (bot - top)

    for i2 in range(5):
        lv = lo + span * i2 / 4
        yy = y(lv)
        d.line([(left, yy), (right, yy)], fill=(22, 29, 39))
        d.text((w - 10, yy), _pxf(lv), font=_f(11), fill=gray, anchor="rm")

    thin = n < 5
    if thin:
        step = (right - left) / max(n - 1, 1)
        pts = [(left + i2 * step, y(c["c"])) for i2, c in enumerate(data)]
        if n == 1:
            pts = [((left + right) / 2, y(data[0]["c"]))]
        if len(pts) > 1:
            d.polygon(pts + [(pts[-1][0], bot), (pts[0][0], bot)], fill=(24, 36, 30))
            d.line(pts, fill=accent_d, width=6, joint="curve")
            d.line(pts, fill=accent, width=3, joint="curve")
        for px0, py0 in pts:
            d.ellipse([px0 - 5, py0 - 5, px0 + 5, py0 + 5], fill=accent)
    else:
        step = (right - left) / n
        off = step / 2
        bw = max(1.6, min(step * 0.58, 18))
        vmax = max((c.get("v") or 0) for c in data) or 1.0
        vbot = h - 32
        for i2, c in enumerate(data):
            cx = left + i2 * step + off
            col = green if c["c"] >= c["o"] else red
            d.line([(cx, y(c["h"])), (cx, y(c["l"]))], fill=col, width=1)
            t, b = y(max(c["o"], c["c"])), y(min(c["o"], c["c"]))
            d.rectangle([cx - bw / 2, t, cx + bw / 2, max(b, t + 2)], fill=col)
            vh = (c.get("v") or 0) / vmax * volh
            if vh > 0.6:
                d.rectangle([cx - bw / 2, vbot - vh, cx + bw / 2, vbot],
                            fill=(26, 58, 44) if col == green else (58, 28, 32))
        closes = [c["c"] for c in data]
        pts = []
        for i2 in range(n):
            seg = closes[max(0, i2 - 19):i2 + 1]
            pts.append((left + i2 * step + off, y(sum(seg) / len(seg))))
        d.line(pts, fill=accent_d, width=5, joint="curve")
        d.line(pts, fill=accent, width=2, joint="curve")

    last = data[-1]
    ly = y(last["c"])
    for x2 in range(left, right, 14):
        d.line([(x2, ly), (min(x2 + 7, right), ly)], fill=accent, width=1)
    lp = _pxf(last["c"])
    lw = d.textlength(lp, font=_f(12, True)) + 16
    d.rounded_rectangle([right - lw - 4, ly - 11, right - 4, ly + 11], 6, fill=accent)
    d.text((right - 4 - lw / 2, ly), lp, font=_f(12, True), fill=(10, 12, 16), anchor="mm")

    d.text((26, h - 26), "VOL \u00b7 %s" % LABELS.get(tf, tf), font=_f(10, True), fill=(58, 68, 82))
    d.text((w - 26, h - 26), time.strftime("%H:%M \u041c\u0421\u041a", time.gmtime(time.time() + 10800)), font=_f(10),
           fill=(58, 68, 82), anchor="ra")

    if thin:
        msg = "\u043c\u0430\u043b\u043e \u0434\u0430\u043d\u043d\u044b\u0445 \u00b7 \u0441\u0432\u0435\u0447\u0438 \u0441\u043e\u0431\u0438\u0440\u0430\u044e\u0442\u0441\u044f"
        tw = d.textlength(msg, font=_f(17, True))
        cx0 = (left + right) / 2 - tw / 2
        cy0 = (top + bot) / 2
        d.rounded_rectangle([cx0 - 18, cy0 - 19, cx0 + tw + 18, cy0 + 19], 10, fill=(10, 14, 20))
        d.text((cx0, cy0 - 10), msg, font=_f(17, True), fill=(150, 162, 178))

    os.makedirs(DIR, exist_ok=True)
    path = f"{DIR}/{mint}_{tf}.png"
    img.save(path, "PNG")
    return path
'''

swap("_ton_candles", "\n_RC: dict = {}", DATA)
swap("pos_chart", "\n\n\n_MODEL_I", POS)
swap("png", "\ndef alert_png", PNGF)

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("patched OK", len(s))
