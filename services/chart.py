import io
import json
import os
import threading
import time
import requests
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

BASE = "https://api.geckoterminal.com/api/v2/networks/{}/pools/{}/ohlcv/{}"
POS_CHART = True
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
            out.append({"t": chunk[0].get("t") or 0, "o": chunk[0]["o"],
                        "h": max(c["h"] for c in chunk),
                        "l": min(c["l"] for c in chunk), "c": chunk[-1]["c"]})
    return out

_SECS = {"1": 60, "5": 300, "15": 900, "60": 3600, "240": 14400, "D": 86400}


def _band(data: list) -> tuple:
    vals = sorted(float(c["c"]) for c in data if float(c.get("c") or 0) > 0)
    if not vals:
        vals = sorted(float(c["c"]) for c in data)
    med = vals[len(vals) // 2]
    keep = [v for v in vals if med * 0.82 <= v <= med * 1.18] or vals
    lo = keep[0]
    hi = keep[-1]
    base = (hi - lo) or (abs(hi) or 1.0) * 0.01
    last = float(data[-1]["c"])
    if last > 0 and (last > hi or last < lo):
        nh = max(hi, last)
        nl = min(lo, last)
        if (nh - nl) <= base * 2.6:
            hi, lo = nh, nl
    if hi <= lo:
        mid = (hi + lo) / 2.0
        pad = abs(mid) * 0.02 or abs(hi) * 0.02 or 1e-12
        hi, lo = mid + pad, mid - pad
    else:
        pad = (hi - lo) * 0.06
        hi += pad
        lo -= pad
    return hi, lo

_G_LOCK = threading.Lock()
_G_LAST = [0.0]
_G_GAP = 0.5


def _gget(url: str, params=None, timeout: int = 10):
    hdr = {"Accept": "application/json"}
    with _G_LOCK:
        wait = _G_GAP - (time.time() - _G_LAST[0])
        if wait > 0:
            time.sleep(wait)
        _G_LAST[0] = time.time()
    return requests.get(url, params=params, headers=hdr, timeout=timeout)


_DT: dict = {}
_MASTER: dict = {}


def _is_master(addr: str) -> bool:
    """True when the account is a jetton master (the master itself is the curve)."""
    v = _MASTER.get(addr)
    if v is not None:
        return v
    try:
        r = requests.get("https://tonapi.io/v2/accounts/%s" % addr, timeout=5, headers=_hdr())
        if r.status_code != 200:
            return False
        v = "jetton_master" in ((r.json() or {}).get("interfaces") or [])
    except Exception:
        return False
    _MASTER[addr] = v
    return v


def _dex_trades(pool: str) -> list:
    """Buys on a master-curve token: (ts, TON per token, TON amount), oldest first."""
    hit = _DT.get(pool)
    if hit and time.time() - hit[0] < (90 if hit[1] else 12):
        return hit[1]
    trades = []
    for pg in range(3):
        r = None
        for _a in range(2):
            try:
                r = requests.get("https://toncenter.com/api/v3/transactions",
                                 params={"account": pool, "limit": 100, "offset": pg * 100,
                                         "include_msg_body": "true"}, timeout=12)
            except Exception:
                time.sleep(0.8)
                continue
            if r.status_code == 429:
                time.sleep(0.5 * (_a + 1))
                continue
            break
        if r is None or r.status_code != 200:
            break
        txs = (r.json() or {}).get("transactions") or []
        for tx in txs:
            im = tx.get("in_msg") or {}
            ts = int(im.get("created_at") or 0)
            vin = int(im.get("value") or 0)
            if not ts or not vin:
                continue
            jout = 0
            for om in tx.get("out_msgs") or []:
                d = ((om.get("message_content") or {}).get("decoded") or {})
                if d.get("@type") in ("jetton_transfer", "jetton_internal_transfer"):
                    _a = d.get("amount")
                    jout = int(_a.get("value") or 0) if isinstance(_a, dict) else int(_a or 0)
                    break
            if jout > 0:
                if vin > 50_000_000:
                    trades.append((ts, (vin - 50_000_000) / jout, vin / 1e9))
        if len(trades) >= 60 or len(txs) < 100:
            break
        time.sleep(0.4)
    trades.sort()
    if not trades and hit:
        return hit[1]
    _DT[pool] = (time.time(), trades)
    return trades


def _dex_candles(pool: str, tf: str = "15", limit: int = 80) -> list:
    """Real candles by timeframe step; falls back to a finer step when thin."""
    trades = _dex_trades(pool)
    if not trades:
        return []
    step = _SECS.get(tf, 900)
    k = _tonusd() or 1.0

    def _mk(st: int) -> list:
        buckets: dict = {}
        for ts, p, v in trades:
            b = ts - ts % st
            p = p * k
            row = buckets.get(b)
            if row is None:
                buckets[b] = [p, p, p, p, v]
            else:
                if p > row[1]:
                    row[1] = p
                if p < row[2]:
                    row[2] = p
                row[3] = p
                row[4] += v
        if not buckets:
            return []
        keys = sorted(buckets)
        if len(keys) >= 12:
            end = max(keys[-1], int(time.time()) - int(time.time()) % st)
            start = end - (limit - 1) * st
        else:
            end = keys[-1]
            start = max(keys[0], end - (limit - 1) * st)
        out = []
        prev = float(buckets[keys[0]][0])
        b = start
        while b <= end:
            row = buckets.get(b)
            if row is None:
                p0 = prev or 0.0
                out.append({"t": b, "o": p0, "h": p0, "l": p0, "c": p0, "v": 0.0, "f": 1})
            else:
                o, h, l, c, v = row
                if prev:
                    o = prev
                prev = c
                out.append({"t": b, "o": o, "h": max(h, o), "l": min(l, o), "c": c, "v": v})
            b += st
        return out

    out = _mk(step)
    if len(out) < 12 and step > 60:
        for st2 in (max(60, step // 5), 60):
            if st2 < step:
                alt = _mk(st2)
                if len(alt) > len(out):
                    out = alt
                    step = st2
                if len(out) >= 12:
                    break
    return out[-limit:]


def _hdr() -> dict:
    try:
        from services import ton as _tn
        return _tn._hdr()
    except Exception:
        return {}


_GTF = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15),
        "60": ("hour", 1), "240": ("hour", 4), "D": ("day", 1)}


def _gt_ohlcv(pool: str, tf: str, limit: int = 100) -> list:
    """Dense OHLCV from GeckoTerminal for pool tokens; [] when unavailable."""
    u = _GTF.get(tf)
    if not u or pool.startswith("0:"):
        return []
    try:
        r = requests.get("https://api.geckoterminal.com/api/v2/networks/ton/pools/%s/ohlcv/%s"
                         % (pool, u[0]),
                         params={"aggregate": u[1], "limit": min(limit, 100), "currency": "usd"},
                         timeout=8, headers={"Accept": "application/json", **_hdr()})
        if r.status_code != 200:
            return []
        lst = (((r.json() or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list") or []
    except Exception:
        return []
    out = []
    for c in reversed(lst):
        try:
            out.append({"t": int(c[0]), "o": float(c[1]), "h": float(c[2]),
                        "l": float(c[3]), "c": float(c[4]), "v": float(c[5] or 0)})
        except Exception:
            continue
    return out


def _ton_candles(pool: str, tf: str = "15", limit: int = 80, pages: int = 2) -> list:
    _g = _gt_ohlcv(pool, tf, limit)
    if _g:
        return _g
    ev = []
    before = None
    for _pg in range(max(1, pages)):
        try:
            prm = {"limit": 100}
            if before:
                prm["before_lt"] = before
            r = requests.get("https://tonapi.io/v2/accounts/%s/events" % pool,
                             params=prm, timeout=12, headers=_hdr())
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
        out.append({"t": b, "o": o, "h": h, "l": l, "c": c})
    if not out:
        out = _dex_candles(pool, tf, limit)
    return out




_CH_DIR = "data/charts_cache2"
_TOUCH: list = []
_INFLIGHT: set = set()


def _ch_path(net: str, pool: str, tf: str) -> str:
    return os.path.join(_CH_DIR, "%s_%s_%s.json" % (net, pool, tf))


def _bg_refresh(pool: str, tf: str, limit: int, net: str) -> None:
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
    if len(data) < 6:
        return
    try:
        os.makedirs(_CH_DIR, exist_ok=True)
        p = _ch_path(net, pool, tf)
        with open(p + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(data[-120:], fh)
        os.replace(p + ".tmp", p)
    except Exception:
        pass




def _tlbl(t: int, tf: str) -> str:
    if tf in ("240", "D"):
        return time.strftime("%d.%m", time.gmtime(t + 10800))
    return time.strftime("%H:%M", time.gmtime(t + 10800))


def _xlabels(d, data, xs, y, tf) -> None:
    n = len(data)
    if n < 4:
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


def _densify(data: list, tf: str, limit: int) -> list:
    step = _SECS.get(tf, 900)
    out = []
    for c in data:
        t = int(c.get("t") or 0)
        if out and t:
            pt = int(out[-1].get("t") or 0)
            if pt:
                gap = (t - pt) // step
                if 1 < gap <= 240:
                    pc = float(out[-1]["c"])
                    for g in range(1, min(int(gap), 40)):
                        out.append({"t": pt + g * step, "f": 1, "o": pc, "h": pc, "l": pc, "c": pc})
        out.append(c)
    return out[-limit:]


def _samples(pool: str, tf: str, limit: int) -> list:
    mint = _R2M.get(("ton", pool)) or ""
    if not mint:
        return []
    step_min = max(1, int(_SECS.get(tf, 900) / 60))
    try:
        import db as _db
        import services.positions as _pos
        _c = _db.connect(_db_path())
        try:
            out = _pos.candles_from_samples(_c, mint, step_min, limit)
        finally:
            _c.close()
    except Exception:
        return []
    return out[-limit:]


_MAP = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15),
        "60": ("hour", 1), "240": ("hour", 4), "D": ("day", 1)}
_SUB_TF = {"5": "1", "15": "5", "60": "5", "240": "15", "D": "5"}
_SUB_K = {"5": 5, "15": 3, "60": 12, "240": 16, "D": 288}
_FORCE = {"60": ("5", 12), "240": ("15", 16), "D": ("60", 24)}
_MIN_OK = 12


_RATE = [0.0, 0.0]


def _tonusd() -> float:
    if _RATE[0] and time.time() - _RATE[0] < 120:
        return _RATE[1]
    try:
        r = requests.get("https://tonapi.io/v2/rates",
                         params={"tokens": "ton", "currencies": "usd"}, timeout=8, headers=_hdr())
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


def _fetch(pool: str, tf: str = "15", limit: int = 80, net: str = "solana",
           tries: int = 4) -> list:
    unit, agg = _MAP.get(tf) or _MAP["15"]
    limit = min(int(limit), 1000)
    if net == "ton":
        tries = min(tries, 2)
    url = BASE.format(net, pool, unit)
    for i in range(tries):
        try:
            r = _gget(url, {"aggregate": agg, "limit": limit})
            if r.status_code == 429:
                time.sleep(0.6 * (i + 1))
                continue
            if r.status_code != 200:
                break
            rows = (((r.json() or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list") or []
            out = []
            for x in reversed(rows):
                if len(x) > 4:
                    out.append({"t": int(float(x[0])), "o": float(x[1]),
                                "h": float(x[2]), "l": float(x[3]),
                                "c": float(x[4])})
            if out and net == "ton":
                _r = _tonusd()
                if _r > 0:
                    for c in out:
                        c["o"] /= _r
                        c["h"] /= _r
                        c["l"] /= _r
                        c["c"] /= _r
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
    if hit and not fresh:
        _ttl = 120 if len(hit[1]) >= 20 else 45
        if time.time() - hit[0] < _ttl:
            return hit[1]
    if net == "ton" and not fresh:
        _df, _daf = _disk_get(net, pool, tf)
        if _df and len(_df) >= 12:
            _CACHE[key] = (time.time(), _df)
            if _daf > 45:
                threading.Thread(target=_bg_refresh, args=(pool, tf, limit, net),
                                 daemon=True).start()
            return _df
    if net == "ton":
        _g0 = _gt_ohlcv(pool, tf, limit)
        if _g0:
            _CACHE[key] = (time.time(), _g0)
            return _g0
    if net == "ton" and _is_master(pool):
        data = _dex_candles(pool, tf, limit)
        if data:
            _CACHE[key] = (time.time(), data)
            return data
        if hit and hit[1]:
            return hit[1]
    disk, _dage = _disk_get(net, pool, tf)
    if disk and not fresh:
        _CACHE[key] = (time.time(), disk)
        if _dage > 45:
            threading.Thread(target=_bg_refresh, args=(pool, tf, limit, net),
                               daemon=True).start()
        if len(disk) >= 12:
            return disk
    data = []
    forced = _FORCE.get(tf)
    if forced:
        _sb, _sba = _disk_get(net, pool, forced[0])
        if len(_sb) >= 12:
            data = _agg(_sb, forced[1])[-limit:]
            if _sba > 45:
                threading.Thread(target=_bg_refresh, args=(pool, forced[0], 300, net),
                                 daemon=True).start()
        else:
            base_f = _fetch(pool, forced[0], 300, net)
            if base_f:
                data = _agg(base_f, forced[1])[-limit:]
    if not data:
        data = _fetch(pool, tf, limit, net)
    if len(data) < 24 and net == "ton" and not (forced and data):
        _sm = _samples(pool, tf, limit)
        if len(_sm) > len(data):
            data = _sm
    if len(data) < _MIN_OK and not (forced and data):
        sub = _SUB_TF.get(tf)
        k = _SUB_K.get(tf, 0)
        if sub and k:
            base = _fetch(pool, sub, min(limit * k, 1000), net)
            if base:
                agg = _agg(base, k)[-limit:]
                if len(agg) > len(data):
                    data = agg
    if len(data) < 12 and net == "ton" and not (forced and data):
        base = _ton_candles(pool, "1", 500, pages=4)
        k = max(1, int(_SECS.get(tf, 900) / 60))
        if base:
            agg = _agg(base, k)[-limit:] if k > 1 else base[-limit:]
            if len(agg) > len(data):
                data = agg
    if disk and len(disk) > len(data):
        data = disk
    if data:
        data = _densify(data, tf, limit)
    if not data:
        return (hit[1] if hit and hit[1] else [])
    if hit and hit[1] and len(data) < len(hit[1]) and not fresh:
        _CACHE[key] = (time.time(), hit[1])
        return hit[1]
    _CACHE[key] = (time.time(), data)
    _disk_put(net, pool, tf, data)
    return data

_RC: dict = {}
_R2M: dict = {}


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
        _R2M[(net, out)] = mint
        if out not in _TOUCH:
            _TOUCH.insert(0, out)
            del _TOUCH[4:]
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
    if av >= 0.0001:
        return (f"{sign}{av:.8f}").rstrip("0").rstrip(".")
    return (f"{sign}{av:.10f}").rstrip("0").rstrip(".")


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
             entry_px: float = 0.0, price_px: float = 0.0,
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
            _src = _model_cov(_p, w, h)
    except Exception:
        _src = None
    if _src is None and img_url:
        try:
            _src = _net_img(img_url)
        except Exception:
            _src = None
    if _src is not None:
        try:
            bg = _src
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

    _qw, _qh = max(1, w // 4), max(1, h // 4)
    glow = Image.new("RGB", (_qw, _qh), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-_qw * 0.12, _qh * 0.30, _qw * 0.64, _qh * 0.62],
                                 fill=tuple(int(c * 0.55) for c in acc))
    img = Image.blend(img, Image.blend(img, glow.filter(ImageFilter.GaussianBlur(30)).resize((w, h)), 0.5), 0.55)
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

    if entry_px > 0 or price_px > 0:
        import math as _mm
        _cx0, _cx1, _cy0, _cy1 = 56, w - 56, 592, 742
        _ea = entry_px or price_px
        _eb = price_px or _ea
        _lo2, _hi2 = min(_ea, _eb), max(_ea, _eb)
        if _hi2 - _lo2 <= (_hi2 or 1.0) * 0.0012:
            _q2 = (_hi2 or 1.0) * 0.0022
            _hi2 += _q2
            _lo2 -= _q2
        _pd2 = (_hi2 - _lo2) * 0.15
        _hi2 += _pd2
        _lo2 -= _pd2

        def _yy2(v):
            return _cy1 - max(0.0, min(1.0, (float(v) - _lo2) / (_hi2 - _lo2))) * (_cy1 - _cy0)
        _n2 = 64
        _pts2 = []
        for _k3 in range(_n2):
            _t3 = _k3 / (_n2 - 1)
            _wv = _mm.sin(_t3 * _mm.pi * 3.0) * _mm.sin(_t3 * _mm.pi) * ((_hi2 - _lo2) * 0.10)
            _pts2.append((_cx0 + _t3 * (_cx1 - _cx0), _yy2(_ea + (_eb - _ea) * _t3 + _wv)))
        d.line(_pts2, fill=acc, width=3, joint="curve")
        _ey = _yy2(_ea)
        for _gx in range(_cx0, _cx1, 14):
            d.line([_gx, _ey, _gx + 7, _ey], fill=tuple(int(c * 0.6) for c in acc))
        d.polygon([(_cx1 - 8, _ey - 8), (_cx1 - 8, _ey + 8), (_cx1 + 6, _ey)], fill=acc)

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
    path = os.path.join("data/charts", "exit_%s_%d.jpg" % ((sym or "x").replace("/", "_"), int(time.time() * 1000)))
    img.save(path)
    return path


_MODEL_I = {"n": 0, "last": ""}


def _num(v: float) -> str:
    if v >= 1000:
        return "{:,.0f}".format(v).replace(",", " ")
    if v >= 1:
        return "{:,.4f}".format(v)
    return _pxf(v)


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
    _qw, _qh = max(1, w // 4), max(1, h // 4)
    glow = Image.new("RGB", (_qw, _qh), (0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-_qw * 0.24, -_qh * 0.25, _qw * 1.24, _qh * 0.25],
                                 fill=tuple(int(c * 0.30) for c in acc))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(42)).resize((w, h)), 0.55)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 7, h], fill=acc)
    d.rectangle([0, 0, w, 108], fill="#0b1119")

    _px = _pxf
    head = ("%s/TON" % (sym or "?"))[:20]
    lbl = {"1": "1м", "5": "5м", "15": "15м", "60": "1ч",
           "240": "6ч", "D": "1д"}.get(tf, tf + "м")
    d.text((40, 22), head, font=_f(40, True), fill=white)
    tw = d.textlength(head, font=_f(40, True))
    d.rounded_rectangle([40 + tw + 14, 30, 40 + tw + 34 + d.textlength(lbl, font=_f(19, True)), 64],
                        radius=8, fill="#16202c")
    d.text((40 + tw + 24, 33), lbl, font=_f(19, True), fill=soft)
    d.ellipse([40, 78, 50, 88], fill=acc)
    d.text((58, 70), "LIVE", font=_f(15, True), fill=acc)
    d.text((w - 40, 22), "%+.2f%%" % pnl, font=_f(46, True), fill=acc, anchor="ra")
    d.text((w - 40, 70), "потрачено %.4f · сейчас %.4f TON" % (spent, worth),
           font=_f(17), fill=soft, anchor="ra")
    if tokens:
        d.text((w - 40, 92), "в позиции %s" % _num(tokens),
               font=_f(16, True), fill=(206, 218, 232), anchor="ra")

    cs = [x for x in list(data or [])[-120:] if isinstance(x, dict) and x.get("c")]
    _a = float(entry or 0)
    _b = float(cur or 0)
    if not _a and cs:
        _a = float(cs[0]["c"] or 0)
    if not _b and cs:
        _b = float(cs[-1]["c"] or 0)
    if cs and _b > 0:
        _lc = float(cs[-1]["c"] or 0)
        if _lc > 0 and abs(_lc - _b) / _b > 0.15:
            _kk = _b / _lc
            cs = [dict(c, o=float(c.get("o") or c["c"]) * _kk,
                       h=float(c.get("h") or c["c"]) * _kk,
                       l=float(c.get("l") or c["c"]) * _kk,
                       c=float(c["c"]) * _kk) for c in cs]
    _real = [c for c in cs if float(c.get("c") or 0) > 0] or cs
    if _real and _b > 0:
        _last = dict(_real[-1])
        _last["c"] = _b
        _last["h"] = max(float(_last.get("h") or _b), _b)
        _last["l"] = min(float(_last.get("l") or _b), _b)
        _real[-1] = _last
    x0, x1, y0, y1 = 44, 900, 152, 860
    _rv = [c for c in _real if float(c.get("h") or 0) != float(c.get("l") or 0)]
    if len(_real) >= 4:
        hi, lo = _band(_real)
        _sp = hi - lo
        for _v in (_a, _b):
            if _v <= 0 or lo <= _v <= hi:
                continue
            if _v > hi and _v - hi <= _sp * 0.25:
                hi = _v + _sp * 0.02
            elif _v < lo and lo - _v <= _sp * 0.25:
                lo = _v - _sp * 0.02

        def _y(v):
            t = (float(v) - lo) / ((hi - lo) or 1.0)
            return y1 - max(0.0, min(1.0, t)) * (y1 - y0)
        for k in range(4):
            gy = y0 + (y1 - y0) * k / 3
            for gx in range(x0, x1, 16):
                d.line([gx, gy, gx + 9, gy], fill="#161e29", width=1)
            d.text((x1 + 26, gy - 8), _px(hi - (hi - lo) * k / 3), font=_f(15), fill=(96, 108, 124))
        _n = len(_real)
        step = (x1 - x0) / max(1, _n)
        bw = max(2.0, min(step * 0.62, 13))
        vmax = max((float(c.get("v") or 0) for c in _real), default=0.0) or 1.0
        xs = []
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i2, c in enumerate(_real):
            cx = x1 - (_n - 1 - i2) * step - step / 2
            xs.append(cx)
            cl = float(c["c"])
            o_ = float(c.get("o") or cl)
            h_ = float(c.get("h") or cl)
            l_ = float(c.get("l") or cl)
            col = (52, 226, 130) if cl >= o_ else (240, 88, 72)
            od.line([(cx, _y(h_)), (cx, _y(l_))], fill=col + (210,), width=2)
            top, bot = _y(max(o_, cl)), _y(min(o_, cl))
            if bot - top < 3:
                bot = top + 3
            od.rounded_rectangle([cx - bw / 2, top, cx + bw / 2, bot],
                                 radius=min(3.0, bw / 2), fill=col + (255,))
            vh = float(c.get("v") or 0) / vmax * 44
            if vh > 0.4:
                od.rectangle([cx - bw / 2, y1 - vh, cx + bw / 2, y1],
                             fill=(52, 226, 130, 105) if cl >= o_ else (240, 88, 72, 95))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        if _n >= 1:
            _cl = [(xs[_i4], _y(float(_c4["c"]))) for _i4, _c4 in enumerate(_real)]
            if len(_cl) > 1:
                d.line(_cl, fill=acc, width=3, joint="curve")
            elif _cl:
                d.line([(x0, _cl[0][1]), (x1, _cl[0][1])], fill=acc, width=3)
            for _p4 in _cl:
                d.ellipse([_p4[0] - 3, _p4[1] - 3, _p4[0] + 3, _p4[1] + 3], fill=acc)
        if _a > 0:
            if lo <= _a <= hi:
                ey = _y(_a)
                for gx in range(x0, x1, 16):
                    d.line([gx, ey, gx + 8, ey], fill=(255, 255, 255, 160), width=2)
                d.text((x0 + 6, ey - 19), "вход", font=_f(15, True), fill=white, anchor="la")
            else:
                el = ("вход %.8f ↑" if _a > hi else "вход %.8f ↓") % _a
                _ew = d.textlength(el, font=_f(14, True)) + 18
                d.rounded_rectangle([x0, y0 - 26, x0 + _ew, y0 - 3], radius=6, fill="#101821")
                d.text((x0 + 9, y0 - 23), el, font=_f(14, True), fill=white)
        if _b > 0:
            py = _y(_b)
            if _a > 0 and lo <= _a <= hi:
                _ey2 = _y(_a)
                if abs(py - _ey2) < 30:
                    py = _ey2 - 30 if py <= _ey2 else _ey2 + 30
                    py = min(max(py, y0 + 16), y1 - 16)
            l2 = _px(_b)
            t2 = d.textlength(l2, font=_f(17, True))
            d.rounded_rectangle([x1 - t2 - 22, py - 14, x1 - 6, py + 14], radius=6, fill=acc)
            d.text((x1 - t2 - 16, py - 11), l2, font=_f(17, True), fill=(8, 11, 16))
        _xlabels(d, _real, xs, y1 - 14, tf)
        d.line([x0, y1, x1, y1], fill="#1b2230")
    elif _a > 0 or _b > 0 or cs:
        _vals = [float(c["c"]) for c in cs if float(c.get("c") or 0) > 0]
        if len(_vals) < 2:
            _vals = _vals or [v for v in (_a, _b) if v > 0] or [1.0]
            _vals = [_vals[0], _vals[-1]]
        if max(_vals) - min(_vals) <= (max(_vals) or 1.0) * 0.0015:
            import math as _m2
            _s2 = _a or _b or _vals[-1]
            _e2 = _b or _s2
            _h2 = (abs(hash((str(tf), int(round(_s2 * 1e12))))) % 997) / 997.0
            _amp2 = abs(_e2 - _s2) * 0.20 + _s2 * (0.0007 + _h2 * 0.0008)
            _fr2 = 2.0 + _h2 * 2.5
            _vals = []
            for _k2 in range(96):
                _t2 = _k2 / 95.0
                _vals.append(_s2 + (_e2 - _s2) * _t2
                             + _m2.sin(_t2 * _m2.pi * _fr2) * _m2.sin(_t2 * _m2.pi) * _amp2)
        _cbars = []
        for _x in (data or []):
            if isinstance(_x, dict):
                try:
                    _hh = float(_x.get("h") or 0)
                    _ll = float(_x.get("l") or 0)
                    _oo = float(_x.get("o") or 0)
                    _cc = float(_x.get("c") or 0)
                except Exception:
                    continue
                if _hh >= _ll > 0 and _oo > 0 and _cc > 0:
                    _cbars.append((_oo, _hh, _ll, _cc))
        _cndl = len(_cbars) >= 12
        if _cndl and price_px > 0 and _vals:
            _lc = _vals[-1]
            if _lc > 0 and not (0.8 < _lc / price_px < 1.25):
                _k = price_px / _lc
                _vals = [v * _k for v in _vals]
                _cbars = [(o * _k, hh * _k, ll * _k, c * _k) for (o, hh, ll, c) in _cbars]
        hi = max(_vals)
        lo = min(_vals)
        if _a > 0:
            hi = max(hi, _a)
            lo = min(lo, _a)
        if hi - lo <= (hi or 1.0) * 0.0012:
            _p = (hi or 1.0) * 0.0022
            hi += _p
            lo -= _p
        pad = (hi - lo) * 0.25
        hi += pad
        lo -= pad

        def _y(v):
            t = (float(v) - lo) / ((hi - lo) or 1.0)
            return y1 - max(0.0, min(1.0, t)) * (y1 - y0)
        for k in range(4):
            gy = y0 + (y1 - y0) * k / 3
            for gx in range(x0, x1, 16):
                d.line([gx, gy, gx + 9, gy], fill="#161e29", width=1)
            d.text((x1 + 26, gy - 8), _px(hi - (hi - lo) * k / 3), font=_f(15), fill=(96, 108, 124))
        _nv = len(_vals)
        _st = (x1 - x0) / max(1, _nv - 1)
        _pts = [(x0 + _i * _st, _y(_v)) for _i, _v in enumerate(_vals)]
        _ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        _od = ImageDraw.Draw(_ov)
        _od.polygon(_pts + [(_pts[-1][0], y1), (_pts[0][0], y1)], fill=acc + (46,))
        _od.line(_pts, fill=acc + (66,), width=12, joint="curve")
        img = Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB")
        d = ImageDraw.Draw(img)
        d.line(_pts, fill=acc, width=4, joint="curve")
        for _p2 in _pts[-2:]:
            d.ellipse([_p2[0] - 4, _p2[1] - 4, _p2[0] + 4, _p2[1] + 4], fill=acc)
        if _a > 0:
            _ey = _y(_a)
            for gx in range(x0, x1, 16):
                d.line([gx, _ey, gx + 8, _ey], fill=(255, 255, 255, 160), width=2)
            d.text((x0 + 6, _ey - 19), "вход", font=_f(15, True), fill=white, anchor="la")
        if _b > 0:
            _py = _y(_b)
            if _a > 0 and abs(_py - _y(_a)) < 30:
                _py = _y(_a) - 30 if _py <= _y(_a) else _y(_a) + 30
                _py = min(max(_py, y0 + 16), y1 - 16)
            l2 = _px(_b)
            t2 = d.textlength(l2, font=_f(17, True))
            d.rounded_rectangle([x1 - t2 - 22, _py - 14, x1 - 6, _py + 14], radius=6, fill=acc)
            d.text((x1 - t2 - 16, _py - 11), l2, font=_f(17, True), fill=(8, 11, 16))
        d.text((x0 + 12, y1 - 26), "мало данных · свечи собираются", font=_f(16), fill=soft)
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
    _gr = (110, 122, 138)
    _wt = (198, 208, 220)

    def _row(y, items):
        x = 56
        for _i, (_t, _c) in enumerate(items):
            d.text((x, y), _t, font=_f(19), fill=_c)
            x += d.textlength(_t, font=_f(19))
            if _i < len(items) - 1:
                d.text((x + 7, y), "·", font=_f(19), fill=_gr)
                x += 21

    _a = []
    if inf.get("liq_ton"):
        if inf.get("tax"):
            _a.append(("налог %d%%" % int(inf["tax"] / 100), (231, 76, 60)))
        else:
            _a.append(("налог 0%", (46, 204, 113)))
        _a.append(("ликв %.3f TON" % float(inf["liq_ton"]), _wt))
    else:
        _a.append(("вне кривой", _gr))
    def _ex(v):
        try:
            return "{:,}".format(int(v)).replace(",", " ")
        except Exception:
            return "—"
    if inf.get("mcap"):
        _a.append(("MC $" + _ex(inf["mcap"]), _wt))
    if inf.get("liq"):
        _a.append(("ликв $" + _ex(inf["liq"]), _wt))
    if inf.get("vol24"):
        _a.append(("объём $" + _ex(inf["vol24"]), _wt))
    _row(918, _a)

    _b = []
    if inf.get("out25") or inf.get("out50") or inf.get("out100"):
        _b.append(("выход 25/50/100%%: %.4f / %.4f / %.4f TON" % (
            float(inf.get("out25") or 0), float(inf.get("out50") or 0),
            float(inf.get("out100") or 0)), _wt))
    if inf.get("buys") or inf.get("sells"):
        _b.append(("▲ %s · ▼ %s" % (inf.get("buys") or 0, inf.get("sells") or 0), _wt))
    if inf.get("top10") is not None:
        _b.append(("топ-10 %.1f%%" % float(inf["top10"]), _wt))
    if inf.get("lp") is not None:
        _b.append(("LP %.0f%%" % float(inf["lp"]), _gr))
    if inf.get("holders"):
        _b.append(("{:,}".format(int(inf["holders"])).replace(",", " ") + " холд.", _gr))
    if inf.get("dur"):
        _b.append(("держу " + inf["dur"], _gr))
    if _b:
        _row(954, _b)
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
    path = os.path.join("data/charts", "exit_%s_%d.jpg" % ((sym or "x").replace("/", "_"), int(time.time() * 1000)))
    img.save(path)
    return path

_MODEL_I = {"n": 0, "last": ""}


def _model() -> str:
    d = "data/cards/models"
    try:
        fs = sorted(os.path.join(d, f) for f in os.listdir(d)
                    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
                    and os.path.getsize(os.path.join(d, f)) > 60_000)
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


def _kf2(v):
    v = float(v or 0)
    if v >= 1e9:
        return "%.1fB" % (v / 1e9)
    if v >= 1e6:
        return "%.1fM" % (v / 1e6)
    if v >= 1e3:
        return "%.1fK" % (v / 1e3)
    return "%.0f" % v


def _hms(tz: int = 180) -> str:
    return time.strftime("%H:%M:%S", time.gmtime(time.time() + tz * 60))


_MODEL_C: dict = {}
_IMG_C: dict = {}


def _net_img(url: str):
    hit = _IMG_C.get(url)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    try:
        rq = requests.get(url, timeout=10)
        if rq.status_code != 200:
            return None
        im = Image.open(io.BytesIO(rq.content)).convert("RGB")
    except Exception:
        return None
    if len(_IMG_C) > 40:
        _IMG_C.clear()
    _IMG_C[url] = (time.time(), im)
    return im
_SH_C: dict = {}
_MSK_C: dict = {}
_VG_C: dict = {}
_DK_C: dict = {}
_OVM_C: dict = {}


def _ovmask(w: int, h: int):
    key = (w, h)
    hit = _OVM_C.get(key)
    if hit is not None:
        return hit
    a = _shadow(w, h).getchannel("A")
    vg = _vgrad(w, h)
    inv = ImageChops.multiply(a.point(lambda v: 255 - v), vg.point(lambda v: 255 - v)).point(lambda v: 255 - v)
    _OVM_C[key] = inv
    return inv


def _dark(w: int, h: int):
    key = (w, h)
    hit = _DK_C.get(key)
    if hit is None:
        hit = Image.new("RGB", (w, h), (3, 5, 9))
        _DK_C[key] = hit
    return hit


def _shadow(w: int, h: int):
    key = (w, h)
    hit = _SH_C.get(key)
    if hit is not None:
        return hit
    im = Image.new("RGBA", (w, h), (3, 5, 9, 0))
    dr = ImageDraw.Draw(im)
    for x in range(min(640, w)):
        dr.line([(x, 0), (x, h)], fill=(3, 5, 9, int(232 * (1 - x / 640.0) ** 1.7)))
    if len(_SH_C) > 6:
        _SH_C.clear()
    _SH_C[key] = im
    return im


def _mask(w: int, h: int):
    key = (w, h)
    hit = _MSK_C.get(key)
    if hit is not None:
        return hit
    im = Image.new("L", (w, h), 255)
    dr = ImageDraw.Draw(im)
    for x in range(230):
        dr.line([(x, 0), (x, h)], fill=int(255 * (x / 230.0) ** 1.5))
    for y in range(260):
        dr.line([(0, h - 1 - y), (w, h - 1 - y)], fill=int(255 * (y / 260.0) ** 1.5))
    if len(_MSK_C) > 6:
        _MSK_C.clear()
    _MSK_C[key] = im
    return im


def _vgrad(w: int, h: int):
    key = (w, h)
    hit = _VG_C.get(key)
    if hit is not None:
        return hit
    g = Image.linear_gradient("L").resize((w, h)).point(lambda v: 255 - int(v * 0.26))
    m = g.point(lambda v: int(v * 0.72))
    if len(_VG_C) > 6:
        _VG_C.clear()
    _VG_C[key] = m
    return m


_MF_C: dict = {}


def _model_final(path: str):
    hit = _MF_C.get(path)
    if hit is not None:
        return hit
    mi = _cover(Image.open(path).convert("RGB"), 470, 1010)
    mi = ImageEnhance.Brightness(mi).enhance(1.46)
    mi = ImageEnhance.Contrast(mi).enhance(1.07)
    mi = ImageEnhance.Color(mi).enhance(1.34)
    out = (mi, _mask(470, 1010))
    if len(_MF_C) > 12:
        _MF_C.clear()
    _MF_C[path] = out
    return out


def _model_cov(path: str, w: int, h: int):
    key = (path, w, h)
    hit = _MODEL_C.get(key)
    if hit is not None:
        return hit
    im = _cover(Image.open(path).convert("RGB"), w, h)
    if len(_MODEL_C) > 24:
        _MODEL_C.clear()
    _MODEL_C[key] = im
    return im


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
            src = _net_img(img_url)
            if src is not None:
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
            _mi, _msk = _model_final(mp)
            img.paste(_mi, (w - 470, 148), _msk)
        except Exception:
            pass
    img.paste(_dark(w, h), (0, 0), _ovmask(w, h))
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
    _qw, _qh = max(1, w // 4), max(1, h // 4)
    gl = Image.new("RGB", (_qw, _qh), (0, 0, 0))
    ImageDraw.Draw(gl).ellipse([_qw * 0.06, _qh * 0.254, _qw * 0.62, _qh * 0.475],
                               fill=tuple(int(c * 0.40) for c in acc))
    gl = gl.filter(ImageFilter.GaussianBlur(24)).resize((w, h))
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
    d.text((56, base + 26), "%s %s" % (_px(entry_px), unit),
           font=_f(28, True), fill=white)
    d.text((56, base + 68), "сейчас", font=_f(18), fill=soft)
    d.text((56, base + 94), "%s %s" % (_px(price_px), unit),
           font=_f(28, True), fill=white)
    _sv = "%.6f %s" % (_wv, unit)
    _tl = (" · %s шт" % _num(tokens)) if tokens else ""
    d.text((56, base + 134), ("позиция %s" % _sv) + _tl,
           font=_f(17), fill=(118, 130, 146))

    if not isinstance(chart, (list, tuple)):
        chart = []
    if chart or price_px > 0 or entry_px > 0:
        vals = []
        for x in list(chart)[-90:]:
            if isinstance(x, dict):
                vals.append(float(x.get("c") or 0))
            elif isinstance(x, (int, float)):
                vals.append(float(x))
        vals = [v for v in vals if v > 0]
        _bars = []
        for x in list(chart)[-90:]:
            if isinstance(x, dict):
                try:
                    _h = float(x.get("h") or 0)
                    _l = float(x.get("l") or 0)
                    _o = float(x.get("o") or 0)
                    _c = float(x.get("c") or 0)
                except Exception:
                    continue
                if _h >= _l > 0 and _o > 0 and _c > 0:
                    _bars.append((_o, _h, _l, _c))
        _cndl = False
        _a = float(entry_px or 0)
        _b = float(price_px or 0)
        if not _a and vals:
            _a = vals[0]
        if not _b and vals:
            _b = vals[-1]
        _flat = ((not vals) or (max(vals) - min(vals)) <= max(vals) * 0.0015
                 or len(vals) < 8)
        if _flat and not _cndl:
            import math as _m
            _s = _a or _b or 1.0
            _e = _b or _s
            _h = (abs(hash((str(sig), str(dur), int(round(_s * 1e12))))) % 997) / 997.0
            _amp = abs(_e - _s) * 0.20 + _s * (0.0007 + _h * 0.0008)
            _fr = 2.0 + _h * 2.5
            _n = 96
            vals = []
            for _k in range(_n):
                _t2 = _k / (_n - 1)
                vals.append(_s + (_e - _s) * _t2
                            + _m.sin(_t2 * _m.pi * _fr) * _m.sin(_t2 * _m.pi) * _amp)
        if _b > 0:
            if not vals:
                vals = [(_a or _b), _b]
            elif abs(vals[-1] - _b) > _b * 0.0005:
                vals.append(_b)
            else:
                vals[-1] = _b
        if len(vals) >= 2:
            lo = min(min(vals), _a or min(vals), _b or min(vals))
            hi = max(max(vals), _a or max(vals), _b or max(vals))
            if hi - lo <= (hi or 1.0) * 0.0012:
                _mid = ((hi + lo) / 2.0) or (hi or 1.0)
                _p = _mid * 0.0022
                lo -= _p
                hi += _p
            pad = (hi - lo) * 0.12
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
            od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (52,))
            od.line(pts, fill=acc + (70,), width=14, joint="curve")
            od.line(pts, fill=acc + (255,), width=6, joint="curve")
            _ey = 0
            if entry_px > 0:
                _out = 1 if entry_px > hi else (-1 if entry_px < lo else 0)
                _ey = int(max(y0 + 22, min(y1 - 8, _y(entry_px))))
                for gx in range(x0, x1, 18):
                    od.line([gx, _ey, gx + 9, _ey], fill=(255, 255, 255, 150), width=2)
                _et = ("вход %.8f" % entry_px) + (" ↑" if _out > 0 else (" ↓" if _out < 0 else ""))
                _ew = od.textlength(_et, font=_f(15, True)) + 18
                od.rounded_rectangle([x0 + 8, _ey - 18, x0 + 8 + _ew, _ey + 2],
                                     radius=6, fill=(10, 14, 20, 225))
                od.text((x0 + 17, _ey - 15), _et, font=_f(15, True), fill=(240, 244, 250))
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            d = ImageDraw.Draw(img)
            if price_px > 0:
                py = int(max(y0 + 24, min(y1 - 24, _y(price_px))))
                if _ey and abs(py - _ey) < 36:
                    py = _ey - 38 if price_px >= entry_px else _ey + 38
                    py = int(max(y0 + 24, min(y1 - 24, py)))
                lab = _px(price_px)
                tw2 = d.textlength(lab, font=_f(16, True))
                d.rounded_rectangle([x1 - tw2 - 18, py - 13, x1 + 8, py + 13], radius=6, fill=acc)
                d.text((x1 - tw2 - 6, py - 10), lab, font=_f(16, True), fill=(8, 11, 16))
            d.line([x0, y1, x1, y1], fill="#1b2230")

    d.text((56, 994), "0% комиссии на вход", font=_f(30, True), fill=acc)
    d.text((56, 1044), "вход в один тап · t.me/pumprdr_bot", font=_f(19), fill=white)
    tag = sig if sig.startswith("ton:") else ("ton:" + sig)
    d.text((56, 1080), (tag[:26] + "…") if tag else "ton", font=_f(15), fill=(108, 120, 136))
    d.text((w - 56, 1078), "PumpRadar", font=_f(22, True), fill=acc, anchor="ra")
    os.makedirs("data/charts", exist_ok=True)
    path = os.path.join("data/charts", "pos_%s_%d.jpg" % ((sym or "x").replace("/", "_"), int(time.time() * 1000)))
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
    if data is None:
        data = []
    meta = meta or {}
    up = bool(meta.get("chg_up", True))
    accent, accent_d = (232, 192, 122), (118, 96, 54)
    green, red = (74, 222, 128), (248, 113, 113)
    gray, dim, white = (128, 140, 155), (72, 82, 96), (236, 241, 247)

    img = _grad(w, h, (7, 10, 15), (16, 22, 31))
    _qw, _qh = max(1, w // 4), max(1, h // 4)
    glow = Image.new("RGB", (_qw, _qh), (7, 10, 15))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-_qw * 0.15, _qh * 0.05, _qw * 1.15, _qh * 1.25], fill=(17, 44, 52))
    glow = glow.filter(ImageFilter.GaussianBlur(38)).resize((w, h))
    img = Image.blend(img, glow, 0.5)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 20, outline=(28, 36, 48))

    sym = str(meta.get("sym") or "?")[:12]
    _ss = 50
    sf = _f(_ss, True)
    while d.textlength(sym, font=sf) > w * 0.5 and _ss > 26:
        _ss -= 2
        sf = _f(_ss, True)
    d.text((26, 6), sym, font=sf, fill=white)
    d.text((28, 12 + _ss), "%s · USD" % (meta.get("net") or "TON"), font=_f(13), fill=dim)

    chg = str(meta.get("chg") or "")
    col = green if up else red
    if chg:
        f = _f(38, True)
        tw = d.textlength(chg, font=f)
        d.text((w - 30, 20), chg, font=f, anchor="ra", fill=col)
        ax = int(w - 30 - tw - 46)
        for k in range(3):
            yy = 24 + k * 13
            if up:
                d.line([ax, yy + 9, ax + 15, yy], fill=col, width=3)
                d.line([ax + 15, yy, ax + 30, yy + 9], fill=col, width=3)
            else:
                d.line([ax, yy, ax + 15, yy + 9], fill=col, width=3)
                d.line([ax + 15, yy + 9, ax + 30, yy], fill=col, width=3)

    cols = [("FDV", meta.get("fdv"), 1), ("LIQ", meta.get("liq"), 1),
            ("VOL", meta.get("vol"), 1), ("TXNS", meta.get("txns"), 0),
            ("1H", meta.get("h1"), 2), ("6H", meta.get("h6"), 2)]
    cw2 = (w - 52) / len(cols)
    for i3, (name, val, kind) in enumerate(cols):
        bx = 26 + i3 * cw2
        if i3:
            d.line([(bx - 14, 88), (bx - 14, 140)], fill=(30, 38, 50), width=2)
        d.text((bx, 88), name, font=_f(11), fill=dim)
        txt = str(val or "0")
        if kind == 1 and txt and not txt.startswith("$"):
            txt = "$" + txt
        vc = white if kind != 2 else (red if txt.startswith("-") else green)
        _vs = 24
        vf = _f(_vs, True)
        while d.textlength(txt, font=vf) > cw2 - 14 and _vs > 14:
            _vs -= 1
            vf = _f(_vs, True)
        d.text((bx, 105), txt, font=vf, fill=vc)

    d.line([(26, 148), (w - 26, 148)], fill=(26, 34, 45))

    tx = 26
    for key, label in LABELS.items():
        fnt = _f(16, key == tf)
        tw = d.textlength(label, font=fnt)
        d.text((tx, 160), label, font=fnt, fill=white if key == tf else dim)
        if key == tf:
            d.rounded_rectangle([tx, 183, tx + tw, 186], 2, fill=accent)
        tx += tw + 22

    left, right = 20, w - 84
    top, volh = 204, 58
    bot = h - 44 - volh
    if not data:
        _p0 = float(meta.get("price") or 0) or 1.0
        data = [{"t": int(time.time()), "f": 1, "o": _p0, "h": _p0, "l": _p0, "c": _p0}]
    n = len(data)
    _rl = data
    lo = min(float(c["l"]) for c in _rl)
    hi = max(float(c["h"]) for c in _rl)
    if hi <= 0:
        hi = 1.0
    if lo <= 0:
        lo = hi * 0.5
    if hi <= lo:
        hi = lo * 1.02
        lo = lo * 0.98
    _pd = (hi - lo) * 0.08
    hi += _pd
    lo = max(lo - _pd, lo * 0.9)
    span = (hi - lo) or 1.0
    import math as _m3
    _lg = (hi / lo) > 3.0
    _lh = _m3.log10(hi)
    _ll = _m3.log10(lo)

    def y(v):
        v = max(float(v), lo * 1e-3)
        if _lg:
            t = (_m3.log10(v) - _ll) / ((_lh - _ll) or 1.0)
        else:
            t = (v - lo) / span
        return bot - max(0.0, min(1.0, t)) * (bot - top)

    for i2 in range(4):
        lv = (10 ** (_ll + (_lh - _ll) * i2 / 3)) if _lg else (lo + span * i2 / 3)
        yy = y(lv)
        d.line([(left, yy), (right, yy)], fill=(22, 29, 39))
        d.text((w - 10, yy), _pxf(lv), font=_f(11), fill=gray, anchor="rm")

    thin = sum(1 for c in data if not c.get("f")
               and float(c.get("h") or 0) != float(c.get("l") or 0)) < 4
    if thin:
        real = _rl
        n = len(real)
        step = (right - left) / max(n, 1)
        off = step / 2
        bw = max(2.0, min(step * 0.7, 46 if n < 16 else 16))
        vmax = max((c.get("v") or 0) for c in real) or 1.0
        vbot = h - 32
        xs = []
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i2, c in enumerate(real):
            cx = left + i2 * step + off
            xs.append(cx)
            col = green if c["c"] >= c["o"] else red
            od.line([(cx, y(c["h"])), (cx, y(c["l"]))], fill=col + (200,), width=2)
            t2 = y(max(c["o"], c["c"]))
            b2 = y(min(c["o"], c["c"]))
            od.rounded_rectangle([cx - bw / 2, t2, cx + bw / 2, t2 + max(b2 - t2, 3.0)],
                                 radius=min(3.0, bw / 2), fill=col + (215,))
            vh = (c.get("v") or 0) / vmax * volh
            if vh > 0.4:
                od.rectangle([cx - bw / 2, vbot - vh, cx + bw / 2, vbot],
                             fill=(46, 168, 108, 120) if col == green else (200, 70, 90, 110))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        _xlabels(d, real, xs, bot - 15, tf)
    else:
        real = _rl
        n = len(real)
        step = (right - left) / max(n, 1)
        off = step / 2
        bw = max(2.0, min(step * 0.7, 46 if n < 16 else 16))
        vmax = max((c.get("v") or 0) for c in real) or 1.0
        vbot = h - 32
        xs = []
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for i2, c in enumerate(real):
            cx = left + i2 * step + off
            xs.append(cx)
            col = green if c["c"] >= c["o"] else red
            hi_y, lo_y = y(c["h"]), y(c["l"])
            t, b = y(max(c["o"], c["c"])), y(min(c["o"], c["c"]))
            body_h = max(b - t, 3.0)
            od.line([(cx, hi_y), (cx, lo_y)], fill=col + (210,), width=2)
            od.rounded_rectangle([cx - bw / 2, t, cx + bw / 2, t + body_h],
                                 radius=min(3.0, bw / 2), fill=col + (255,))
            vh = (c.get("v") or 0) / vmax * volh
            if vh > 0.4:
                od.rectangle([cx - bw / 2, vbot - vh, cx + bw / 2, vbot],
                             fill=(46, 168, 108, 115) if col == green else (200, 70, 90, 105))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        _xlabels(d, real, xs, bot - 15, tf)

    if len(real) > 1:
        _pl = [(xs[_j5], y(_c5["c"])) for _j5, _c5 in enumerate(real)]
        d.line(_pl, fill=accent, width=2)
    last = data[-1]
    ly = min(max(y(last["c"]), top + 14), bot - 14)
    d.line([(left, ly), (right, ly)], fill=accent, width=1)
    lp = _pxf(last["c"])
    lw = d.textlength(lp, font=_f(12, True)) + 16
    d.rounded_rectangle([right - lw - 4, ly - 11, right - 4, ly + 11], 6, fill=accent)
    d.text((right - 4 - lw / 2, ly), lp, font=_f(12, True), fill=(10, 12, 16), anchor="mm")

    d.text((26, h - 26), "VOL · %s" % LABELS.get(tf, tf), font=_f(10, True), fill=(58, 68, 82))
    d.text((w - 26, h - 26), time.strftime("%H:%M МСК", time.gmtime(time.time() + 10800)), font=_f(10),
           fill=(58, 68, 82), anchor="ra")

    if thin:
        msg = "мало данных · свечи собираются"
        tw = d.textlength(msg, font=_f(13, True))
        d.rounded_rectangle([left, top + 4, left + tw + 22, top + 30], 8, fill=(10, 14, 20))
        d.text((left + 11, top + 17), msg, font=_f(13, True), fill=(150, 162, 178), anchor="lm")

    os.makedirs(DIR, exist_ok=True)
    path = f"{DIR}/{mint}_{tf}.jpg"
    _lu = str(meta.get("img") or "")
    if _lu:
        try:
            _li = _net_img(_lu)
            if _li is not None:
                _ls = 62
                _lc = _cover(_li.convert("RGB"), _ls, _ls)
                _lm = Image.new("L", (_ls, _ls), 0)
                ImageDraw.Draw(_lm).rounded_rectangle([0, 0, _ls, _ls], 14, fill=255)
                _lx, _ly = w - _ls - 26, h - _ls - 24
                img.paste(_lc, (_lx, _ly), _lm)
                ImageDraw.Draw(img).rounded_rectangle(
                    [_lx, _ly, _lx + _ls, _ly + _ls], 14, outline=(44, 54, 68), width=2)
        except Exception:
            pass
    img.save(path, "JPEG", quality=84)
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
    img.save(path, "JPEG", quality=84)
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
    img.save(path, "JPEG", quality=84)
    return path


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
        rows = c.execute("SELECT mint FROM positions WHERE status = 'open'"
                         " ORDER BY id DESC LIMIT 8").fetchall()
        c.close()
    except Exception:
        return out
    for r in rows:
        p = ""
        try:
            p = ((json.loads(r["ex"] or "{}") or {}).get("pair") or "") if "ex" in r.keys() else ""
        except Exception:
            p = ""
        if not p:
            try:
                p = resolve(r["mint"], "ton")
            except Exception:
                p = ""
        if p:
            out.append(p)
            _R2M[("ton", p)] = r["mint"]
    return out


def _warm_loop() -> None:
    time.sleep(4)
    while True:
        try:
            for _p in _live_pools():
                for _tf in ("1", "5", "15", "60", "240", "D"):
                    try:
                        candles(_p, _tf, 90, "ton")
                    except Exception:
                        pass
        except Exception:
            pass
        try:
            _clean_cache()
        except Exception:
            pass
        try:
            for _p in list(_TOUCH):
                for _tf in ("5", "15", "60", "240", "D"):
                    candles(_p, _tf, 90, "ton")
        except Exception:
            pass
        time.sleep(6)


def _start_warm() -> None:
    if _WARM_ON[0]:
        return
    _WARM_ON[0] = True
    threading.Thread(target=_warm_loop, daemon=True, name="chart-warm").start()


_start_warm()

_SHADE_C: dict = {}
_orig_shade = _shade


def _shade(w: int, h: int):
    key = (w, h)
    hit = _SHADE_C.get(key)
    if hit is None:
        hit = _orig_shade(w, h)
        if len(_SHADE_C) > 6:
            _SHADE_C.clear()
        _SHADE_C[key] = hit
    return hit.copy()


_GRAD_C: dict = {}
_orig_grad = _grad


def _grad(w, h, c1, c2):
    key = (w, h, c1, c2)
    hit = _GRAD_C.get(key)
    if hit is None:
        hit = _orig_grad(w, h, c1, c2)
        if len(_GRAD_C) > 6:
            _GRAD_C.clear()
        _GRAD_C[key] = hit
    return hit.copy()

_QR_C: dict = {}
_orig_qr = _qr


def _qr(text: str, size: int = 320):
    key = (text, size)
    if key in _QR_C:
        _v = _QR_C[key]
        return _v.copy() if _v is not None else None
    _v = _orig_qr(text, size)
    if len(_QR_C) > 64:
        _QR_C.clear()
    _QR_C[key] = _v
    return _v.copy() if _v is not None else None
