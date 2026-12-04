import os
import time
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = "https://api.geckoterminal.com/api/v2/networks/{}/pools/{}/ohlcv/{}"
TFS = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15),
       "60": ("minute", 60), "240": ("minute", 240), "D": ("day", 1)}
LABELS = {"1": "1м", "5": "5м", "15": "15м", "60": "1ч", "240": "4ч", "D": "1д"}
DIR = "data/charts"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def _f(sz, bold=False):
    for p in ((FONTB if bold else FONT), FONT):
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            continue
    return ImageFont.load_default()

def _agg(rows: list, n: int) -> list:
    out = []
    for i in range(0, len(rows), n):
        chunk = rows[i:i + n]
        if chunk:
            out.append({"o": chunk[0]["o"], "h": max(c["h"] for c in chunk),
                        "l": min(c["l"] for c in chunk), "c": chunk[-1]["c"]})
    return out

_SECS = {"1": 60, "5": 300, "15": 900, "60": 3600, "240": 14400, "D": 86400}


def _ton_candles(pool: str, tf: str = "15", limit: int = 80) -> list:
    try:
        r = requests.get("https://tonapi.io/v2/accounts/%s/events" % pool,
                         params={"limit": 100}, timeout=15)
        if r.status_code != 200:
            return []
        ev = (r.json() or {}).get("events") or []
    except Exception:
        return []
    usd = 0.0
    try:
        rr = requests.get("https://tonapi.io/v2/rates",
                          params={"tokens": "ton", "currencies": "usd"}, timeout=10)
        if rr.status_code == 200:
            d = (rr.json() or {}).get("rates") or {}
            usd = float((((d.get("TON") or d.get("ton") or {}).get("prices") or {})
                         .get("USD")) or 0)
    except Exception:
        usd = 0.0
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
            if usd:
                p *= usd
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


_MAP = {"5": ("minute", 5), "15": ("minute", 15), "60": ("hour", 1), "240": ("hour", 4)}


def _fetch(pool: str, tf: str = "15", limit: int = 80, net: str = "solana") -> list:
    unit, agg = _MAP.get(tf, ("minute", 15))
    try:
        r = requests.get(BASE.format(net, pool, unit), params={"aggregate": agg, "limit": limit},
                         headers={"Accept": "application/json"}, timeout=10)
        if r.status_code != 200:
            return _ton_candles(pool, tf, limit) if net == "ton" else []
        rows = (((r.json() or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list") or []
        out = []
        for x in reversed(rows):
            if len(x) > 4:
                out.append({"o": float(x[1]), "h": float(x[2]), "l": float(x[3]), "c": float(x[4])})
        return out
    except Exception:
        return _ton_candles(pool, tf, limit) if net == "ton" else []

_CACHE = {}

def candles(pool: str, tf: str = "15", limit: int = 80, net: str = "solana",
            fresh: bool = False) -> list:
    import time as _t
    key = (net, pool, tf, limit)
    hit = _CACHE.get(key)
    if hit and not fresh and _t.time() - hit[0] < 45:
        return hit[1]
    data = _fetch(pool, tf, limit, net)
    if not data and net == "ton":
        data = _ton_candles(pool, tf, limit)
    if data and len(data) < 12 and tf in ("240", "D"):
        _sub = "60" if tf == "240" else "240"
        _k = 4 if tf == "240" else 6
        try:
            _b = _fetch(pool, _sub, limit * _k, net)
            if _b:
                data = _agg(_b, _k)[-limit:]
        except Exception:
            pass
    if not data and hit and hit[1]:
        return hit[1]
    _CACHE[key] = (_t.time(), data)
    return data

_RC: dict = {}


def _ds_pool(mint: str) -> str:
    try:
        r = requests.get(f"https://api.dexscreener.com/latest/dex/tokens/{mint}", timeout=10)
        if r.status_code != 200:
            return ""
        ps = (r.json() or {}).get("pairs") or []
        if not ps:
            return ""
        p = max(ps, key=lambda x: ((x.get("liquidity") or {}).get("usd") or 0))
        return p.get("pairAddress") or ""
    except Exception:
        return ""


def resolve(mint: str, net: str = "solana") -> str:
    key = (net, mint)
    hit = _RC.get(key)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    out = ""
    for i in range(2):
        try:
            r = requests.get("https://api.geckoterminal.com/api/v2/networks/%s/tokens/%s/pools" % (net, mint),
                             headers={"Accept": "application/json"}, timeout=10)
            if r.status_code == 429:
                time.sleep(0.8 * (i + 1))
                continue
            if r.status_code == 200:
                data = (r.json() or {}).get("data") or []
                if data:
                    out = ((data[0].get("attributes") or {}).get("address")) or ""
            break
        except Exception:
            break
    if not out:
        out = _ds_pool(mint)
    if out:
        _RC[key] = (time.time(), out)
    return out

_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _pxf(v):
    """Подпись цены: компактно для крупных, подстрочные нули для пыли."""
    try:
        v = float(v or 0)
    except (TypeError, ValueError):
        return "—"
    if v == 0:
        return "0"
    sign = "-" if v < 0 else ""
    av = abs(v)
    if av >= 1000:
        return f"{sign}{av:,.0f}"
    if av >= 1:
        return f"{sign}{av:.3g}"
    if av >= 0.001:
        return (f"{sign}{av:.6f}").rstrip("0").rstrip(".")
    frac = f"{av:.18f}".split(".")[1]
    zeros = len(frac) - len(frac.lstrip("0"))
    sig = frac.lstrip("0")[:4].rstrip("0") or "0"
    return f"{sign}0.0{str(zeros).translate(_SUB)}{sig}"


def _compact(v):
    try:
        v = float(v)
    except Exception:
        return "?"
    for lim, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(v) >= lim:
            return f"{v / lim:.2f}{suf}"
    return f"{v:.2f}"

def _cover(im, w: int, h: int):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def _shade(w: int, h: int):
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(h - 1, 1)
        v = int(6 + 16 * (1 - t))
        col.putpixel((0, y), (v, v + 3, v + 7))
    return col.resize((w, h))


def exit_png(pct: int, pnl_pct: float, spent: float, worth: float, unit: str,
             sym: str, sig: str, name: str = "", img_url: str = "",
             w: int = 1000, h: int = 1000) -> str:
    import os
    from PIL import ImageEnhance, ImageFilter
    ok = pnl_pct >= 0
    acc = (52, 231, 149) if ok else (255, 86, 106)
    soft = (158, 170, 186)
    white = (244, 248, 252)
    img = _shade(w, h)
    avatar = None
    _src = None
    try:
        _p = _model()
        if _p:
            _src = Image.open(_p).convert("RGB")
    except Exception:
        _src = None
    if _src is None and img_url:
        try:
            rq = requests.get(img_url, timeout=10)
            if rq.status_code == 200:
                _src = Image.open(io.BytesIO(rq.content)).convert("RGB")
        except Exception:
            _src = None
    if _src is not None:
        try:
            bg = _cover(_src, w, h)
            bg = ImageEnhance.Brightness(bg).enhance(0.40)
            bg = ImageEnhance.Color(bg).enhance(1.35)
            img = Image.blend(img, bg, 0.90)
            avatar = _cover(_src, 150, 150)
        except Exception:
            avatar = None

    grad = Image.new("L", (w, 1))
    for x in range(w):
        grad.putpixel((x, 0), int(238 * (1 - x / w) ** 1.1))
    img = Image.composite(Image.new("RGB", (w, h), (3, 5, 9)), img, grad.resize((w, h)))
    bot = Image.linear_gradient("L").resize((w, 420))
    img.paste(Image.new("RGB", (w, 420), (3, 5, 9)), (0, h - 420), bot)

    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-120, 300, 640, 620], fill=tuple(int(c * 0.55) for c in acc))
    img = Image.blend(img, Image.blend(img, glow.filter(ImageFilter.GaussianBlur(120)), 0.5), 0.55)
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, 10, h], fill=acc)
    d.rectangle([w - 4, 0, w, h], fill=tuple(int(c * 0.5) for c in acc))

    d.text((64, 58), "PUMPRADAR", font=_f(22, True), fill=(150, 162, 180))
    d.text((64 + d.textlength("PUMPRADAR", font=_f(22, True)) + 14, 58),
           "· ТЕРМИНАЛ", font=_f(22), fill=(96, 108, 124))

    chip = "ЗАКРЫТО %d%%" % pct
    cw = d.textlength(chip, font=_f(19, True))
    d.rounded_rectangle([w - 64 - cw - 34, 48, w - 64, 96], radius=24, fill=acc)
    d.text((w - 64 - cw - 17, 58), chip, font=_f(19, True), fill=(6, 10, 14))

    ay = 150
    if avatar is not None:
        m2 = Image.new("L", (150, 150), 0)
        ImageDraw.Draw(m2).ellipse([0, 0, 150, 150], fill=255)
        img.paste(avatar, (64, ay), m2)
        d.ellipse([64, ay, 214, ay + 150], outline=acc, width=3)
    else:
        d.ellipse([64, ay, 214, ay + 150], fill="#141c26", outline=acc, width=3)
        d.text((139, ay + 72), (sym or "?")[:1].upper(), font=_f(64, True), fill=white, anchor="mm")

    d.text((240, ay + 20), (name or sym or "?")[:22], font=_f(34, True), fill=white)
    d.text((240, ay + 78), "%s/TON" % (sym or "?"), font=_f(22), fill=soft)

    d.text((64, 336), "РЕЗУЛЬТАТ ПОЗИЦИИ", font=_f(19), fill=soft)
    txt = "%+.2f%%" % pnl_pct
    sz = 168
    while sz > 70 and d.textlength(txt, font=_f(sz, True)) > w - 150:
        sz -= 8
    d.text((58, 372), txt, font=_f(sz, True), fill=acc)
    _dl = worth - spent
    d.text((64, 372 + sz + 16), "%s%.6f %s" % ("+" if _dl >= 0 else "−", abs(_dl), unit),
           font=_f(38, True), fill=white)

    py = 762
    d.rounded_rectangle([56, py, w - 56, py + 148], radius=28, fill="#0d141c",
                        outline="#1d2735", width=2)
    for i, (lab, val) in enumerate((("ВХОД", "%.6f %s" % (spent, unit)),
                                    ("ИТОГО", "%.6f %s" % (worth, unit)))):
        cx = 88 + i * 430
        d.text((cx, py + 26), lab, font=_f(17), fill=soft)
        d.text((cx, py + 58), val, font=_f(30, True), fill=white)

    d.text((64, h - 74), (sig[:30] + "…") if (sig and sig != "paper") else "paper",
           font=_f(18), fill=(112, 124, 140))
    d.text((w - 64, h - 74), "t.me/pumprdr_bot", font=_f(20, True), fill=acc, anchor="ra")

    os.makedirs("data/charts", exist_ok=True)
    path = os.path.join("data/charts", "exit_%s_%d.png" % ((sym or "x").replace("/", "_"), int(time.time() * 1000)))
    img.save(path)
    return path


_MODEL_I = {"n": 0, "last": ""}


def _model() -> str:
    d = "data/cards/models"
    try:
        fs = sorted(os.path.join(d, f) for f in os.listdir(d)
                    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
                    and os.path.getsize(os.path.join(d, f)) > 120_000)
        if fs:
            _MODEL_I["n"] += 1
            pick = fs[_MODEL_I["n"] % len(fs)]
            if pick == _MODEL_I["last"] and len(fs) > 1:
                pick = fs[(_MODEL_I["n"] + 1) % len(fs)]
            _MODEL_I["last"] = pick
            return pick
    except Exception:
        pass
    try:
        rq = requests.get("https://loremflickr.com/600/1200/girl,neon", timeout=8)
        if rq.status_code == 200 and len(rq.content) > 5000:
            p = os.path.join("data/cards/models", "lf_%d.jpg" % int(time.time() * 1000))
            with open(p, "wb") as fh:
                fh.write(rq.content)
            return p
    except Exception:
        pass
    return ""
def _qr(text: str, size: int = 320):
    try:
        import qrcode
        q = qrcode.QRCode(box_size=8, border=1)
        q.add_data(text)
        q.make(fit=True)
        return q.make_image(fill_color="black", back_color="white").convert("RGB").resize((size, size))
    except Exception:
        return None


def _chart_foot(d, w, h, sym, soft):
    d.rectangle([0, h - 30, w, h], fill="#0e141b")
    d.text((22, h - 22), "PumpRadar · %s · %s" % (sym, _hms()),
           font=_f(13), fill=soft)
    d.text((w - 22, h - 22), "торгуй без комиссий", font=_f(13, True),
           fill=(46, 204, 113), anchor="ra")


def _chart_foot(d, w, h, sym, soft):
    d.rectangle([0, h - 30, w, h], fill="#0e141b")
    d.text((22, h - 22), "PumpRadar · %s · %s" % (sym, _hms()),
           font=_f(13), fill=soft)
    d.text((w - 22, h - 22), "торгуй без комиссий", font=_f(13, True),
           fill=(46, 204, 113), anchor="ra")


def _kf2(v):
    v = float(v or 0)
    if v >= 1e9:
        return "%.1fB" % (v / 1e9)
    if v >= 1e6:
        return "%.1fM" % (v / 1e6)
    if v >= 1e3:
        return "%.1fK" % (v / 1e3)
    return "%.0f" % v


def _num(v: float) -> str:
    if v >= 1000:
        return "{:,.0f}".format(v).replace(",", " ")
    if v >= 1:
        return "{:,.4f}".format(v)
    return _pxf(v)


def pos_chart(data, entry: float, cur: float, sym: str, tf: str = "15", pnl: float = 0.0,
              spent: float = 0.0, worth: float = 0.0, w: int = 1000, h: int = 760,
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
    lbl = {"5": "5м", "15": "15м", "60": "1ч", "240": "6ч"}.get(tf, tf + "м")
    d.text((40, 22), head, font=_f(40, True), fill=white)
    tw = d.textlength(head, font=_f(40, True))
    d.rounded_rectangle([40 + tw + 14, 30, 40 + tw + 34 + d.textlength(lbl, font=_f(19, True)), 64],
                        radius=8, fill="#16202c")
    d.text((40 + tw + 24, 33), lbl, font=_f(19, True), fill=soft)
    d.ellipse([40, 78, 50, 88], fill=acc)
    d.text((58, 70), "LIVE", font=_f(15, True), fill=acc)
    d.text((w - 40, 22), "%+.2f%%" % pnl, font=_f(46, True), fill=acc, anchor="ra")
    d.text((w - 40, 70), "потрачено %.4f · сейчас %.4f TON" % (spent, worth), font=_f(17), fill=soft, anchor="ra")
    if tokens:
        d.text((w - 40, 92), "в позиции %s" % _num(tokens), font=_f(16, True), fill=(206, 218, 232), anchor="ra")

    cs = [x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")]
    vals = [float(c["c"]) for c in cs]
    if len(vals) > 2:
        sv = sorted(vals)
        lo = sv[max(0, int(len(sv) * 0.02) - 1)]
        hi = sv[min(len(sv) - 1, int(len(sv) * 0.98))]
        if hi <= lo:
            lo, hi = sv[0], sv[-1]
        if hi <= lo:
            hi = lo * 1.02 or 1.0
        pad = (hi - lo) * 0.09
        lo -= pad
        hi += pad
        x0, x1, y0, y1 = 44, 792, 152, 612

        def _y(v):
            return y1 - max(0.0, min(1.0, (float(v) - lo) / (hi - lo))) * (y1 - y0)
        for k in range(5):
            gy = y0 + (y1 - y0) * k / 4
            for gx in range(x0, x1, 16):
                d.line([gx, gy, gx + 9, gy], fill="#161e29", width=1)
            d.text((x1 + 12, gy - 8), _px(hi - (hi - lo) * k / 4), font=_f(15), fill=(96, 108, 124))
        step = (x1 - x0) / max(1, len(cs) - 1)
        bw = max(3, min(13, int(step * 0.7)))
        for i2, c in enumerate(cs):
            cx = x0 + i2 * step
            o_ = float(c.get("o") or c["c"]); cl = float(c["c"])
            h_ = float(c.get("h") or cl); l_ = float(c.get("l") or cl)
            col = (46, 204, 113) if cl >= o_ else (231, 76, 60)
            d.line([cx, _y(h_), cx, _y(l_)], fill=col, width=2)
            top, bot = _y(max(o_, cl)), _y(min(o_, cl))
            if bot - top < 2:
                bot = top + 2
            d.rectangle([cx - bw / 2, top, cx + bw / 2, bot], fill=col)
        if entry > 0:
            if lo <= entry <= hi:
                ey = _y(entry)
                for gx in range(x0, x1, 16):
                    d.line([gx, ey, gx + 8, ey], fill=(255, 255, 255, 160), width=2)
                d.text((x1 - 4, ey - 19), "вход $", font=_f(15, True), fill=white, anchor="ra")
            else:
                el = ("вход $%.8f ↑" if entry > hi else "вход $%.8f ↓") % entry
                d.rounded_rectangle([x0, y0 - 26, x0 + 182, y0 - 3], radius=6, fill="#101821")
                d.text((x0 + 9, y0 - 23), el, font=_f(14, True), fill=white)
        if cur > 0:
            py = _y(cur)
            l2 = _px(cur)
            t2 = d.textlength(l2, font=_f(17, True))
            d.rounded_rectangle([x1 - t2 - 16, py - 14, x1 + 10, py + 14], radius=6, fill=acc)
            d.text((x1 - t2 - 4, py - 11), l2, font=_f(17, True), fill=(8, 11, 16))
        d.line([x0, y1, x1, y1], fill="#1b2230")
    else:
        d.text((w / 2, 380), "нет данных по свечам", font=_f(24), fill=soft, anchor="mm")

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
    row1 = []
    if inf.get("mcap"):
        row1.append("MC $" + _kf(inf["mcap"]))
    if inf.get("liq"):
        row1.append("Ликв $" + _kf(inf["liq"]))
    if inf.get("vol24"):
        row1.append("Объём $" + _kf(inf["vol24"]))
    if row1:
        d.text((56, 918), "  ·  ".join(row1), font=_f(21), fill=(160, 172, 186))
    row2 = []
    if inf.get("holders"):
        row2.append("{:,}".format(int(inf["holders"])).replace(",", " ") + " холдеров")
    if inf.get("dur"):
        row2.append("держу " + inf["dur"])
    if row2:
        d.text((56, 954), "  ·  ".join(row2), font=_f(21), fill=(160, 172, 186))
    if inf.get("bar"):
        bf = _f(24, True)
        d.text((56, 992), inf["bar"], font=bf, fill=(200, 210, 222))
        d.text((56 + d.textlength(inf["bar"], font=bf) + 16, 992),
               "%d%%" % int(inf.get("rng") or 0), font=_f(22, True), fill=acc)
        d.text((56, 1028), "▲ вход · ● цена", font=_f(17), fill=(132, 144, 160))
    d.text((56, 1062), "0% комиссии на вход", font=_f(30, True), fill=acc)
    d.text((56, 1100), "вход в один тап · t.me/pumprdr_bot", font=_f(19), fill=white)
    tag = sig if sig.startswith("ton:") else ("ton:" + sig)
    d.text((56, 1136), (tag[:24] + "…") if tag else "ton", font=_f(15), fill=(108, 120, 136))
    d.text((w - 56, 1134), "PumpRadar", font=_f(22, True), fill=acc, anchor="ra")
    os.makedirs("data/charts", exist_ok=True)
    path = os.path.join("data/charts", "exit_%s_%d.png" % ((sym or "x").replace("/", "_"), int(time.time() * 1000)))
    img.save(path)
    return path


_MODEL_I = {"n": 0, "last": ""}


def _model() -> str:
    d = "data/cards/models"
    try:
        fs = sorted(os.path.join(d, f) for f in os.listdir(d)
                    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
                    and os.path.getsize(os.path.join(d, f)) > 120_000)
        if fs:
            _MODEL_I["n"] += 1
            pick = fs[_MODEL_I["n"] % len(fs)]
            if pick == _MODEL_I["last"] and len(fs) > 1:
                pick = fs[(_MODEL_I["n"] + 1) % len(fs)]
            _MODEL_I["last"] = pick
            return pick
    except Exception:
        pass
    try:
        rq = requests.get("https://loremflickr.com/600/1200/girl,neon", timeout=8)
        if rq.status_code == 200 and len(rq.content) > 5000:
            p = os.path.join("data/cards/models", "lf_%d.jpg" % int(time.time() * 1000))
            with open(p, "wb") as fh:
                fh.write(rq.content)
            return p
    except Exception:
        pass
    return ""
def _qr(text: str, size: int = 320):
    try:
        import qrcode
        q = qrcode.QRCode(box_size=8, border=1)
        q.add_data(text)
        q.make(fit=True)
        return q.make_image(fill_color="black", back_color="white").convert("RGB").resize((size, size))
    except Exception:
        return None


def _chart_foot(d, w, h, sym, soft):
    d.rectangle([0, h - 30, w, h], fill="#0e141b")
    d.text((22, h - 22), "PumpRadar · %s · %s" % (sym, _hms()),
           font=_f(13), fill=soft)
    d.text((w - 22, h - 22), "торгуй без комиссий", font=_f(13, True),
           fill=(46, 204, 113), anchor="ra")


def _chart_foot(d, w, h, sym, soft):
    d.rectangle([0, h - 30, w, h], fill="#0e141b")
    d.text((22, h - 22), "PumpRadar · %s · %s" % (sym, _hms()),
           font=_f(13), fill=soft)
    d.text((w - 22, h - 22), "торгуй без комиссий", font=_f(13, True),
           fill=(46, 204, 113), anchor="ra")


def _kf2(v):
    v = float(v or 0)
    if v >= 1e9:
        return "%.1fB" % (v / 1e9)
    if v >= 1e6:
        return "%.1fM" % (v / 1e6)
    if v >= 1e3:
        return "%.1fK" % (v / 1e3)
    return "%.0f" % v


def pos_chart(data, entry: float, cur: float, sym: str, tf: str = "15", pnl: float = 0.0,
              spent: float = 0.0, worth: float = 0.0, w: int = 1000, h: int = 760,
              info: dict = None, tz: int = 180, tokens: float = 0.0) -> str:
    import os
    from PIL import ImageDraw, ImageEnhance, ImageFilter
    os.makedirs("data/charts", exist_ok=True)
    acc = (46, 204, 113) if pnl >= 0 else (231, 76, 60)
    soft = (124, 136, 152)
    white = (240, 244, 250)
    img = Image.new("RGB", (w, h), "#080b10")
    try:
        _mp = _model()
        if _mp:
            _mi = _cover(Image.open(_mp).convert("RGB"), w, h)
            _mi = ImageEnhance.Brightness(_mi).enhance(0.28)
            _mi = ImageEnhance.Color(_mi).enhance(1.35)
            img = Image.blend(img, _mi, 0.88)
            img = Image.blend(img, Image.new("RGB", (w, h), (5, 8, 13)), 0.42)
    except Exception:
        pass
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-240, -300, w + 240, 300], fill=tuple(int(c * 0.30) for c in acc))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(170)), 0.55)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 7, h], fill=acc)
    d.rectangle([0, 0, w, 108], fill="#0b1119")

    _px = _pxf
    head = ("%s/TON" % (sym or "?"))[:20]
    lbl = {"5": "5м", "15": "15м", "60": "1ч", "240": "6ч"}.get(tf, tf + "м")
    d.text((40, 22), head, font=_f(40, True), fill=white)
    tw = d.textlength(head, font=_f(40, True))
    d.rounded_rectangle([40 + tw + 14, 30, 40 + tw + 34 + d.textlength(lbl, font=_f(19, True)), 64],
                        radius=8, fill="#16202c")
    d.text((40 + tw + 24, 33), lbl, font=_f(19, True), fill=soft)
    d.ellipse([40, 78, 50, 88], fill=acc)
    d.text((58, 70), "LIVE", font=_f(15, True), fill=acc)
    d.text((w - 40, 22), "%+.2f%%" % pnl, font=_f(46, True), fill=acc, anchor="ra")
    d.text((w - 40, 70), "потрачено %.4f · сейчас %.4f TON" % (spent, worth), font=_f(17), fill=soft, anchor="ra")
    if tokens:
        d.text((w - 40, 92), "в позиции %s" % _num(tokens), font=_f(16, True), fill=(206, 218, 232), anchor="ra")

    cs = [x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")]
    if 1 < len(cs) < 8:
        _n = 24
        _o = []
        for _k in range(_n):
            _t = _k / (_n - 1) * (len(cs) - 1)
            _a = int(_t)
            _b = min(_a + 1, len(cs) - 1)
            _v = float(cs[_a]["c"]) * (1 - (_t - _a)) + float(cs[_b]["c"]) * (_t - _a)
            _o.append({"o": _v, "h": _v, "l": _v, "c": _v})
        cs = _o
    vals = [float(c["c"]) for c in cs]
    if len(vals) > 2:
        sv = sorted(vals)
        lo = sv[max(0, int(len(sv) * 0.05) - 1)]
        hi = sv[min(len(sv) - 1, int(len(sv) * 0.95))]
        if hi <= lo:
            lo, hi = sv[0], sv[-1]
        for _v in (cur, entry):
            if _v and _v > 0:
                lo = min(lo, _v)
                hi = max(hi, _v)
        if hi <= lo:
            hi = lo * 1.02 or 1.0
        _min = (lo + hi) / 2 * 0.012
        if hi - lo < _min:
            _m = (lo + hi) / 2
            lo, hi = _m - _min / 2, _m + _min / 2
        pad = (hi - lo) * 0.09
        lo -= pad
        hi += pad
        x0, x1, y0, y1 = 44, w - 150, 152, 612

        def _y(v):
            return y1 - max(0.0, min(1.0, (float(v) - lo) / (hi - lo))) * (y1 - y0)
        for k in range(5):
            gy = y0 + (y1 - y0) * k / 4
            for gx in range(x0, x1, 16):
                d.line([gx, gy, gx + 9, gy], fill="#161e29", width=1)
            d.text((x1 + 12, gy - 8), _px(hi - (hi - lo) * k / 4), font=_f(15), fill=(96, 108, 124))
        step = (x1 - x0) / max(1, len(cs) - 1)
        bw = max(3, min(13, int(step * 0.7)))
        for i2, c in enumerate(cs):
            cx = x0 + i2 * step
            o_ = float(c.get("o") or c["c"]); cl = float(c["c"])
            h_ = float(c.get("h") or cl); l_ = float(c.get("l") or cl)
            col = (46, 204, 113) if cl >= o_ else (231, 76, 60)
            d.line([cx, _y(h_), cx, _y(l_)], fill=col, width=2)
            top, bot = _y(max(o_, cl)), _y(min(o_, cl))
            if bot - top < 2:
                bot = top + 2
            d.rectangle([cx - bw / 2, top, cx + bw / 2, bot], fill=col)
        if entry > 0:
            if lo <= entry <= hi:
                ey = _y(entry)
                for gx in range(x0, x1, 16):
                    d.line([gx, ey, gx + 8, ey], fill=(255, 255, 255, 150), width=2)
                _el = "вход $%s" % _px(entry)
                _ew = d.textlength(_el, font=_f(14, True))
                _ey2 = (ey - 24) if abs(_y(cur) - ey) > 30 else (ey + 6)
                d.rounded_rectangle([x0 + 2, _ey2 - 2, x0 + 14 + _ew, _ey2 + 19], radius=5, fill="#0e1620")
                d.text((x0 + 8, _ey2), _el, font=_f(14, True), fill=white)
            else:
                el = ("вход $%.8f ↑" if entry > hi else "вход $%.8f ↓") % entry
                d.rounded_rectangle([x0, y0 - 26, x0 + 182, y0 - 3], radius=6, fill="#101821")
                d.text((x0 + 9, y0 - 23), el, font=_f(14, True), fill=white)
        if cur > 0:
            py = _y(cur)
            l2 = _px(cur)
            t2 = d.textlength(l2, font=_f(17, True))
            d.rounded_rectangle([x1 - t2 - 16, py - 14, x1 + 10, py + 14], radius=6, fill=acc)
            d.text((x1 - t2 - 4, py - 11), l2, font=_f(17, True), fill=(8, 11, 16))
        d.line([x0, y1, x1, y1], fill="#1b2230")
    else:
        d.text((w / 2, 380), "нет данных по свечам", font=_f(24), fill=soft, anchor="mm")

    inf = info or {}
    row = []
    if inf.get("lo24") and inf.get("hi24"):
        row.append("24ч %.8f – %.8f" % (inf["lo24"], inf["hi24"]))
    if inf.get("vol24"):
        row.append("Объём $" + _kf2(inf["vol24"]))
    if inf.get("liq"):
        row.append("Ликв $" + _kf2(inf["liq"]))
    if inf.get("mcap"):
        row.append("MC $" + _kf2(inf["mcap"]))
    if inf.get("holders"):
        row.append("%d холдеров" % int(inf["holders"]))
    d.line([40, 638, w - 40, 638], fill="#1b2230", width=2)
    if row:
        _x = 40
        for _i, _p in enumerate(row):
            _lbl, _, _val = _p.partition(" ")
            d.text((_x, 654), _lbl + " ", font=_f(18), fill=(142, 155, 172))
            _x += d.textlength(_lbl + " ", font=_f(18))
            d.text((_x, 654), _val, font=_f(18, True), fill=(230, 238, 250))
            _x += d.textlength(_val, font=_f(18, True))
            if _i < len(row) - 1:
                d.text((_x + 4, 654), "·", font=_f(18), fill=(92, 104, 120))
                _x += 18
    d.text((40, 688), "от входа %+.1f%%" % float(inf.get("dist") or 0.0), font=_f(24, True), fill=acc)
    d.text((40, 724), "t.me/pumprdr_bot", font=_f(16), fill=(104, 116, 132))
    d.text((w - 40, 724), "PumpRadar · " + _hms(tz), font=_f(16, True), fill=acc, anchor="ra")
    path = "data/charts/pc_%s_%d.png" % ((sym or "x").replace("/", "_"), int(time.time() * 1000))
    img.save(path)
    return path


def _hms(tz: int = 180) -> str:
    return time.strftime("%H:%M:%S", time.gmtime(time.time() + tz * 60))


def pos_png(pnl_pct: float, spent: float, tokens: float, unit: str, sym: str, sig: str,
            name: str = "", img_url: str = "", entry_px: float = 0.0, price_px: float = 0.0,
            chart=None, dur: str = "", qr_text: str = "",
            info: dict = None, worth: float | None = None, tz: int = 180,
            w: int = 1000, h: int = 1180) -> str:
    from PIL import ImageEnhance, ImageFilter

    _px = _pxf
    ok = pnl_pct >= 0
    acc = (46, 204, 113) if ok else (231, 76, 60)
    soft = (150, 162, 178)
    white = (243, 246, 250)
    img = _shade(w, h)
    avatar = None
    if img_url:
        try:
            rq = requests.get(img_url, timeout=10)
            if rq.status_code == 200:
                src = Image.open(io.BytesIO(rq.content)).convert("RGB")
                bg = _cover(src, w, h)
                bg = ImageEnhance.Brightness(bg).enhance(0.22)
                bg = ImageEnhance.Color(bg).enhance(1.3)
                img = Image.blend(img, bg, 0.9)
                avatar = _cover(src, 84, 84)
        except Exception:
            avatar = None
    mp = _model()
    if mp:
        try:
            mi = Image.open(mp).convert("RGB")
            mw, mh = 470, 1010
            mi = _cover(mi, mw, mh)
            mi = ImageEnhance.Brightness(mi).enhance(1.46)
            mi = ImageEnhance.Contrast(mi).enhance(1.07)
            mi = ImageEnhance.Color(mi).enhance(1.34)
            mask = Image.new("L", (mw, mh), 255)
            md = ImageDraw.Draw(mask)
            for x in range(230):
                md.line([(x, 0), (x, mh)], fill=int(255 * (x / 230.0) ** 1.5))
            for y in range(260):
                md.line([(0, mh - 1 - y), (mw, mh - 1 - y)], fill=int(255 * (y / 260.0) ** 1.5))
            img.paste(mi, (w - mw, 148), mask)
        except Exception:
            pass
    sh = Image.new("RGBA", (w, h), (3, 5, 9, 0))
    sd = ImageDraw.Draw(sh)
    for x in range(640):
        sd.line([(x, 0), (x, h)], fill=(3, 5, 9, int(232 * (1 - x / 640.0) ** 1.7)))
    img = Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB")
    grad = Image.linear_gradient("L").resize((w, h)).point(lambda v: 255 - int(v * 0.26))
    img = Image.composite(Image.new("RGB", (w, h), (3, 5, 9)), img, grad.point(lambda v: int(v * 0.72)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 9, h], fill=acc)
    d.rectangle([12, 0, 14, h], fill=tuple(int(c * 0.32) for c in acc))
    if avatar is not None:
        m2 = Image.new("L", (84, 84), 0)
        ImageDraw.Draw(m2).ellipse([0, 0, 84, 84], fill=255)
        img.paste(avatar, (56, 52), m2)
        d.ellipse([56, 52, 140, 136], outline=(58, 68, 82), width=2)
    d.text((164, 58), "P U M P R A D A R", font=_f(21, True), fill=white)
    d.text((164, 92), "торговый терминал", font=_f(16), fill=(122, 134, 150))
    _lw = d.textlength("торговый терминал", font=_f(16))
    d.ellipse([164 + _lw + 16, 97, 176 + _lw + 16, 109], fill=acc)
    d.text((182 + _lw + 16, 92), "LIVE", font=_f(15, True), fill=acc)
    d.line([56, 168, 470, 168], fill=(30, 38, 50), width=2)
    q = _qr(qr_text or "https://t.me/pumprdr_bot", 300)
    if q is not None:
        d.rounded_rectangle([w - 172, 42, w - 52, 162], radius=14, fill="white")
        img.paste(q.resize((108, 108)), (w - 166, 48))
    d.text((56, 182), ("%s/%s" % (sym, unit))[:22], font=_f(52, True), fill=white)
    d.text((56, 246), (name or sym or "?")[:24], font=_f(20), fill=soft)
    if dur:
        d.text((56, 272), "открыта %s" % dur, font=_f(20), fill=(124, 136, 152))
    gl = Image.new("RGB", (w, h), (0, 0, 0))
    ImageDraw.Draw(gl).ellipse([60, 300, 620, 560], fill=tuple(int(c * 0.40) for c in acc))
    gl = gl.filter(ImageFilter.GaussianBlur(95))
    img = Image.blend(img, Image.blend(img, gl, 0.6), 0.55)
    d = ImageDraw.Draw(img)
    txt = "%+.2f%%" % pnl_pct
    sz = 146
    while sz > 62:
        fnt = _f(sz, True)
        if d.textlength(txt, font=fnt) <= 424:
            break
        sz -= 6
    d.text((52, 318), txt, font=_f(sz, True), fill=acc)
    base = 318 + sz + 28
    _wv = worth if worth is not None else (tokens * price_px)
    _dl = _wv - spent
    _dt = ("+" if _dl >= 0 else "−") + ("%.6f" % abs(_dl))
    d.text((56, base), "◆ " + _dt, font=_f(31, True), fill=acc)
    d.text((56 + d.textlength("◆ " + _dt, font=_f(31, True)) + 10, base + 8),
           "TON", font=_f(19, True), fill=soft)
    base += 38
    d.text((56, base), "вход", font=_f(18), fill=soft)
    d.text((56, base + 26), "%.6f %s" % (spent, unit), font=_f(28, True), fill=white)
    d.text((56, base + 68), "сейчас", font=_f(18), fill=soft)
    _sv = "%.6f %s" % (_wv, unit)
    d.text((56, base + 94), _sv, font=_f(28, True), fill=white)
    if tokens:
        d.text((56 + d.textlength(_sv, font=_f(28, True)) + 14, base + 102),
               "%s шт" % _num(tokens), font=_f(19), fill=soft)
    d.text((56, base + 134), "цена %s USD" % _px(price_px), font=_f(17), fill=(118, 130, 146))

    if isinstance(chart, (list, tuple)) and len(chart) > 2:
        vals = []
        for x in list(chart)[-90:]:
            if isinstance(x, dict):
                vals.append(float(x.get("c") or 0))
            elif isinstance(x, (int, float)):
                vals.append(float(x))
        vals = [v for v in vals if v > 0]
        if len(vals) > 2:
            sv = sorted(vals)
            lo = sv[max(0, int(len(sv) * 0.05) - 1)]
            hi = sv[min(len(sv) - 1, int(len(sv) * 0.95))]
            if hi <= lo:
                lo, hi = sv[0], sv[-1]
            if hi <= lo:
                hi = lo + (lo * 0.01 or 1.0)
            pad = (hi - lo) * 0.14
            lo -= pad
            hi += pad
            x0, x1, y0, y1 = 56, 944, 688, 952

            def _y(v):
                return y1 - max(0.0, min(1.0, (float(v) - lo) / (hi - lo))) * (y1 - y0)
            pts = [(x0 + i2 * (x1 - x0) / (len(vals) - 1), _y(v)) for i2, v in enumerate(vals)]
            ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            od.rounded_rectangle([x0 - 12, y0 - 16, x1 + 12, y1 + 14], radius=16, fill=(6, 9, 14, 172))
            for gy in range(y0, y1 + 1, 36):
                for gx in range(x0, x1, 18):
                    od.line([gx, gy, gx + 8, gy], fill=(255, 255, 255, 18), width=1)
            od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (62,))
            od.line(pts, fill=acc + (255,), width=6, joint="curve")
            if entry_px > 0:
                if lo <= entry_px <= hi:
                    ey = _y(entry_px)
                    for gx in range(x0, x1, 18):
                        od.line([gx, ey, gx + 9, ey], fill=(255, 255, 255, 150), width=2)
                    od.text((x1 - 6, ey - 19), "вход", font=_f(15, True), fill=(240, 244, 250), anchor="ra")
                else:
                    el = ("вход %.8f ↑" if entry_px > hi else "вход %.8f ↓") % entry_px
                    tw3 = od.textlength(el, font=_f(15, True))
                    od.rounded_rectangle([x1 - tw3 - 16, y0 - 22, x1 - 4, y0 + 2], radius=6, fill=(10, 14, 20, 225))
                    od.text((x1 - 9, y0 - 19), el, font=_f(15, True), fill=(240, 244, 250), anchor="ra")
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            d = ImageDraw.Draw(img)
            if price_px > 0:
                py = _y(price_px)
                lab = _px(price_px)
                tw2 = d.textlength(lab, font=_f(16, True))
                d.rounded_rectangle([x1 - tw2 - 18, py - 13, x1 + 8, py + 13], radius=6, fill=acc)
                d.text((x1 - tw2 - 6, py - 10), lab, font=_f(16, True), fill=(8, 11, 16))
            d.line([x0, y1, x1, y1], fill="#1b2230")

    d.text((56, 1000), "0% комиссии на вход", font=_f(30, True), fill=acc)
    d.text((56, 1040), "вход в один тап · t.me/pumprdr_bot", font=_f(19), fill=white)
    tag = sig if sig.startswith("ton:") else ("ton:" + sig)
    d.text((56, 1080), (tag[:26] + "…") if tag else "ton", font=_f(15), fill=(108, 120, 136))
    d.text((w - 56, 1078), "PumpRadar", font=_f(22, True), fill=acc, anchor="ra")
    os.makedirs("data/charts", exist_ok=True)
    path = os.path.join("data/charts", "pos_%s_%d.png" % ((sym or "x").replace("/", "_"), int(time.time() * 1000)))
    img.save(path)
    return path


def _grad(w, h, c1, c2):
    col = Image.new("RGB", (1, h))
    px = col.load()
    for yy in range(h):
        t = yy / max(h - 1, 1)
        px[0, yy] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return col.resize((w, h))


def png(data: list, mint: str, tf: str, meta: dict | None = None, w: int = 1000, h: int = 620) -> str:
    if len(data) < 2:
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
    d.text((26, 60), "%s · USD" % (meta.get("net") or "TON"), font=_f(12), fill=dim)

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
    hs = sorted(c["h"] for c in data)
    ls = sorted(c["l"] for c in data)
    kk = int(len(data) * 0.03)
    hi = hs[len(hs) - 1 - kk] if len(hs) > 6 else hs[-1]
    lo = ls[kk] if len(ls) > 6 else ls[0]
    if hi <= lo:
        hi, lo = max(hs[-1], lo), min(ls[0], hi)
    span = (hi - lo) or (hi or 1.0)

    def y(v):
        return bot - (v - lo) / span * (bot - top)

    for i2 in range(5):
        lv = lo + span * i2 / 4
        yy = y(lv)
        d.line([(left, yy), (right, yy)], fill=(22, 29, 39))
        d.text((w - 10, yy), _pxf(lv), font=_f(11), fill=gray, anchor="rm")

    n = len(data)
    step = (right - left) / max(n, 1)
    bw = max(1.4, min(step * 0.55, 22))
    vmax = max((c.get("v") or 0) for c in data) or 1.0
    vbot = h - 32
    for i2, c in enumerate(data):
        cx = left + i2 * step + step / 2
        col = green if c["c"] >= c["o"] else red
        d.line([(cx, y(c["h"])), (cx, y(c["l"]))], fill=col, width=1)
        t, b = y(max(c["o"], c["c"])), y(min(c["o"], c["c"]))
        d.rounded_rectangle([cx - bw / 2, t, cx + bw / 2, max(b, t + 2)], 2, fill=col)
        vh = (c.get("v") or 0) / vmax * volh
        if vh > 0.6:
            d.rectangle([cx - bw / 2, vbot - vh, cx + bw / 2, vbot],
                        fill=(26, 58, 44) if col == green else (58, 28, 32))

    closes = [c["c"] for c in data]
    pts = []
    for i2 in range(n):
        seg = closes[max(0, i2 - 19):i2 + 1]
        pts.append((left + i2 * step + step / 2, y(sum(seg) / len(seg))))
    if len(pts) > 1:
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

    d.text((26, h - 26), "VOL · %s" % LABELS.get(tf, tf), font=_f(10, True), fill=(58, 68, 82))
    d.text((w - 26, h - 26), time.strftime("%H:%M МСК", time.gmtime(time.time() + 10800)), font=_f(10),
           fill=(58, 68, 82), anchor="ra")

    os.makedirs(DIR, exist_ok=True)
    path = f"{DIR}/{mint}_{tf}.png"
    img.save(path, "PNG")
    return path


def alert_png(sym: str, price: float = 0.0, chg: float = 0.0, mcap: str = "", liq: str = "",
              h1: str = "", holders: str = "", addr: str = "", closes: list | None = None,
              label: str = "ПОЛУЧЕНО", accent: tuple = (240, 196, 118),
              glow_rgb: tuple = (66, 50, 24), w: int = 1000, h: int = 560) -> str:
    img = _grad(w, h, (6, 8, 13), (20, 26, 37))
    glow = Image.new("RGB", (w, h), (6, 8, 13))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-w * 0.25, -h * 0.5, w * 0.5, h * 1.3], fill=glow_rgb)
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    img = Image.blend(img, glow, 0.62)
    d = ImageDraw.Draw(img)

    green, red = (74, 222, 128), (248, 113, 113)
    gray, dim, white = (128, 140, 155), (70, 78, 92), (240, 244, 249)

    for x in range(w - 340, w - 20, 24):
        for y in range(150, h - 70, 24):
            d.ellipse([x, y, x + 2, y + 2], fill=(34, 36, 44))

    _gs = 148 if len(sym or "") <= 3 else (96 if len(sym or "") <= 5 else 66)
    d.text((w - 310, 160 + (148 - _gs) // 2), (sym or "?")[:6], font=_f(_gs, True),
           fill=(28, 26, 22))

    st = Image.new("RGBA", (320, 74), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([1, 1, 318, 72], 9, outline=accent + (255,), width=2)
    sd.text((160, 37), label, font=_f(22, True), fill=accent + (255,), anchor="mm")
    st = st.rotate(-9, expand=True, resample=Image.BICUBIC)
    img.paste(st, (w - 372, 30), st)

    d.text((44, 116), sym or "?", font=_f(86, True), fill=white)
    if price:
        d.text((46, 218), "$%.8g" % price, font=_f(34), fill=gray)
    if chg:
        t = "%+.2f%%" % chg
        tw = d.textlength(t, font=_f(26, True)) + 30
        d.rounded_rectangle([44, 272, 44 + tw, 314], 10,
                            fill=(18, 48, 32) if chg >= 0 else (54, 24, 26))
        d.text((44 + tw / 2, 293), t, font=_f(26, True), anchor="mm",
               fill=green if chg >= 0 else red)

    cols = [("MC", mcap), ("LIQ", liq), ("1Ч", h1), ("ХОЛДЕРЫ", holders)]
    cw = (w - 88) / len(cols)
    for i, (n, v) in enumerate(cols):
        bx = 44 + i * cw
        if i:
            d.line([(bx - 18, 380), (bx - 18, 468)], fill=(36, 38, 46))
        d.text((bx, 386), n, font=_f(10), fill=dim)
        d.text((bx, 402), str(v or "—"), font=_f(26, True), fill=white)

    d.line([(44, h - 66), (w - 44, h - 66)], fill=(40, 36, 26))
    d.text((46, h - 50), (addr[:20] + "…") if len(addr) > 20 else (addr or ""),
           font=_f(12), fill=dim)
    d.text((w - 46, h - 50), "PumpRadar", font=_f(13, True),
           fill=tuple(c * 3 // 4 for c in accent), anchor="ra")

    os.makedirs(DIR, exist_ok=True)
    path = f"{DIR}/alert_{addr or 'x'}_{int(time.time() * 1000)}.png"
    img.save(path, "PNG")
    return path


def new_wallet_png(addr: str, ton_bal: float, usd: float, tg: int, label: str = "",
                   w: int = 1000, h: int = 620) -> str:
    img = _grad(w, h, (6, 9, 14), (16, 26, 22))
    glow = Image.new("RGB", (w, h), (6, 9, 14))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-w * 0.2, -h * 0.6, w * 0.6, h * 1.2], fill=(18, 56, 40))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    img = Image.blend(img, glow, 0.6)
    d = ImageDraw.Draw(img)
    acc = (74, 222, 128)
    soft = (140, 152, 168)
    white = (240, 245, 250)
    d.rectangle([0, 0, 8, h], fill=acc)
    d.text((44, 40), "P U M P R A D A R", font=_f(20, True), fill=white)
    d.text((44, 74), "новый кошелёк", font=_f(16), fill=soft)
    st = Image.new("RGBA", (300, 64), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([1, 1, 298, 62], 8, outline=acc + (255,), width=2)
    sd.text((150, 31), "ПОДКЛЮЧЁН", font=_f(20, True), fill=acc + (255,), anchor="mm")
    st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
    img.paste(st, (w - 360, 34), st)
    d.text((44, 150), "баланс", font=_f(17), fill=soft)
    d.text((44, 182), "%.4f TON" % ton_bal, font=_f(74, True), fill=white)
    d.text((44, 280), "\u2248 $%.2f" % usd, font=_f(30), fill=acc)
    if label:
        d.text((44, 340), label[:32], font=_f(22), fill=soft)
    d.line([(44, h - 150), (w - 44, h - 150)], fill=(34, 42, 52))
    d.text((44, h - 128), "тг: %d" % tg, font=_f(20), fill=soft)
    d.text((44, h - 96), addr, font=_f(19), fill=white)
    d.text((w - 44, h - 96), "PumpRadar", font=_f(20, True), fill=acc, anchor="ra")
    os.makedirs(DIR, exist_ok=True)
    path = f"{DIR}/new_{addr[:10]}_{int(time.time() * 1000)}.png"
    img.save(path, "PNG")
    return path
