#!/usr/bin/env python3
"""429: ретраи, бэкофф, кэш котировок, лимит пулов. Дубли админ-алертов: дедуп."""
import re, sys, pathlib

ROOT = pathlib.Path("/opt/pumprdr")
done, failed = [], []


def sub(path, pattern, repl, flags=re.S, name=""):
    p = ROOT / path
    src = p.read_text(encoding="utf-8")
    rx = re.compile(pattern, flags)
    n = len(rx.findall(src))
    if n != 1:
        print("!! %s :: %s -> совпадений %d" % (path, name, n))
        failed.append("%s:%s" % (path, name))
        return
    p.write_text(rx.sub(repl, src, count=1), encoding="utf-8")
    print("ok %s :: %s" % (path, name))
    done.append("%s:%s" % (path, name))


# ---------- services/ton.py: терпимость к 429 ----------
sub("services/ton.py",
    r"def _get\(path: str, params=None, attempts: int = 2, ttl: float = 0\.0\):",
    "def _get(path: str, params=None, attempts: int = 3, ttl: float = 0.0):",
    flags=0, name="attempts 2->3")

sub("services/ton.py",
    r'            if r\.status_code == 429 or r\.status_code >= 500:\n                raise RuntimeError\(f"http \{r\.status_code\}"\)',
    lambda m: '            if r.status_code == 429 or r.status_code >= 500:\n'
              '                raise RuntimeError("http %s ra=%s" % (r.status_code, r.headers.get("Retry-After") or 0))',
    flags=0, name="retry-after")

sub("services/ton.py",
    r"            time\.sleep\(0\.25 \* \(1\.4 \*\* i\)\)",
    lambda m: '            _msg = str(e)\n'
              '            _ra = 0.0\n'
              '            if "ra=" in _msg:\n'
              '                try:\n'
              '                    _ra = float(_msg.split("ra=")[1])\n'
              '                except Exception:\n'
              '                    _ra = 0.0\n'
              '            _base = 1.2 if "429" in _msg else 0.25 * (1.4 ** i)\n'
              '            time.sleep(min(6.0, max(_base * (i + 1), _ra)))',
    flags=0, name="backoff")

# ---------- services/ton_trading.py ----------
sub("services/ton_trading.py",
    r'def _sim\(offer, ask, units, slip_bps, fee_bps=None, pool=""\):.*?(?=\n\ndef _min_out)',
    lambda m: '''_STON_LOCK = threading.Lock()
_STON_LAST = [0.0]
_STON_GAP = 0.12
_Q_C = {}


def _ston_wait():
    with _STON_LOCK:
        now = time.time()
        p = _STON_GAP - (now - _STON_LAST[0])
        if p < 0:
            p = 0.0
        _STON_LAST[0] = now + p
    if p > 0:
        time.sleep(p)


def _sim(offer, ask, units, slip_bps, fee_bps=None, pool=""):
    ck = (offer, ask, int(units), int(slip_bps), fee_bps, pool)
    hit = _Q_C.get(ck)
    if hit and time.time() - hit[0] < 2.5:
        return hit[1]
    params = {
        "offer_address": offer,
        "ask_address": ask,
        "units": str(int(units)),
        "slippage_tolerance": str(round(slip_bps / 10000, 4)),
        "referral_fee_bps": FEE_BPS if fee_bps is None else str(fee_bps),
        "referral_address": REFERRAL,
    }
    if pool:
        params["pool_address"] = pool
    last = None
    for i in range(4):
        _ston_wait()
        try:
            r = requests.post(STON + "/v1/swap/simulate", params=params, timeout=20)
        except Exception as e:
            last = SwapError("simulate сеть: %s" % e)
            time.sleep(min(4.0, 0.5 * (i + 1)))
            continue
        if r.status_code == 200:
            d = r.json()
            if not int(d.get("ask_units") or 0):
                raise SwapError("маршрут не найден")
            if len(_Q_C) > 800:
                _Q_C.clear()
            _Q_C[ck] = (time.time(), d)
            return d
        if r.status_code == 429 or r.status_code >= 500:
            ra = 0.0
            try:
                ra = float(r.headers.get("Retry-After") or 0)
            except Exception:
                ra = 0.0
            last = SwapError("simulate %s: %s" % (r.status_code, r.text[:120]))
            time.sleep(min(6.0, max(ra, 0.6 * (i + 1))))
            continue
        raise SwapError("simulate %s: %s" % (r.status_code, r.text[:160]))
    raise last or SwapError("simulate: нет ответа")''',
    name="sim retry+cache")

sub("services/ton_trading.py",
    r"def _pools\(mint: str\) -> list:.*?(?=\n\ndef _sim_best)",
    lambda m: '''def _pools(mint: str) -> list:
    hit = _POOL_C.get(mint)
    if hit and time.time() - hit[0] < 90:
        return hit[1]
    out = []
    for i in range(3):
        try:
            r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % mint, timeout=10)
            if r.status_code == 429:
                time.sleep(0.7 * (i + 1))
                continue
            pairs = (r.json() or {}).get("pairs") or []
            st = [x for x in pairs if (x.get("dexId") or "") == "stonfi" and x.get("pairAddress")]
            st.sort(key=lambda x: float((x.get("liquidity") or {}).get("usd") or 0), reverse=True)
            out = [x["pairAddress"] for x in st]
            break
        except Exception:
            time.sleep(0.5 * (i + 1))
    if not out and hit:
        return hit[1]
    _POOL_C[mint] = (time.time(), out)
    return out''',
    name="pools retry+stale")

sub("services/ton_trading.py",
    r"def _sim_best\(offer, ask, units, slip_bps, fee_bps=None, mint=\"\"\):.*?(?=\n\ndef _slip)",
    lambda m: '''def _sim_best(offer, ask, units, slip_bps, fee_bps=None, mint=""):
    pools = _pools(mint)[:4]
    best = None
    for pool in pools:
        try:
            d = _sim(offer, ask, units, slip_bps, fee_bps, pool)
        except Exception:
            continue
        v2 = int((d.get("router") or {}).get("major_version") or 2) == 2
        key = (int(d.get("ask_units") or 0), 1 if v2 else 0)
        if best is None or key > best[0]:
            best = (key, d)
    if best:
        return best[1]
    return _sim(offer, ask, units, slip_bps, fee_bps, pools[0] if pools else "")''',
    name="sim_best cap 4")

sub("services/ton_trading.py",
    r"def token_balance\(addr, mint\):.*?(?=\n\ndef token_meta)",
    lambda m: '''def token_balance(addr, mint):
    last = None
    for i in range(3):
        try:
            d = ton._get("/v2/accounts/%s/jettons/%s" % (ton.raw(addr), ton.raw(mint)),
                         ttl=0, attempts=2)
            if d is not None:
                return int(d.get("balance") or 0)
            break
        except Exception as e:
            last = e
            time.sleep(0.6 * (i + 1))
    m = ton.addr_friendly(mint)
    for i in range(2):
        try:
            for j in ton.jettons(addr):
                if ton.addr_friendly(j["mint"]) == m:
                    return int(j["amount"])
            return 0
        except Exception as e:
            last = e
            time.sleep(0.6 * (i + 1))
    if last is not None:
        raise last
    return 0''',
    name="token_balance retry")

sub("services/ton_trading.py",
    r"def is_curve\(mint: str\) -> bool:.*?(?=\n\ndef quote_sell)",
    lambda m: '''_CURVE_C = {}


def is_curve(mint: str) -> bool:
    hit = _CURVE_C.get(mint)
    if hit and time.time() - hit[0] < 120:
        return hit[1]
    try:
        bonding_data(mint)
        ok = True
    except Exception:
        ok = False
    _CURVE_C[mint] = (time.time(), ok)
    return ok''',
    name="is_curve cache")

# ---------- tg.py: дедуп уведомлений ----------
sub("tg.py", r"async def _ton_watch_loop\(bot: Bot\):",
    lambda m: '''_DEDUP: dict[str, float] = {}


def _dup(key: str, window: float = 600.0) -> bool:
    now = time.time()
    if len(_DEDUP) > 3000:
        for _k in [k for k, v in _DEDUP.items() if v < now - window]:
            _DEDUP.pop(_k, None)
    t = _DEDUP.get(key)
    if t and now - t < window:
        return True
    _DEDUP[key] = now
    return False


async def _ton_watch_loop(bot: Bot):''',
    name="dedup helper")

sub("tg.py",
    r"                prev = snap\.get\(addr\)\n                if js is None:\n                    continue\n                if prev is not None:\n                    old = \{\}\n                    if prev\[1\]:\n                        try:\n                            old = json\.loads\(prev\[1\]\)\n                        except Exception:\n                            old = \{\}\n                    for mint, amt in js\.items\(\):",
    lambda m: '''                prev = snap.get(addr)
                old = {}
                if prev is not None and prev[1]:
                    try:
                        old = json.loads(prev[1]) or {}
                    except Exception:
                        old = {}
                if js is None:
                    js = dict(old)
                else:
                    def _save_now(a=addr, t=cur, j=json.dumps(js)):
                        c = _conn()
                        try:
                            c.execute(
                                "INSERT INTO ton_snap (addr, ton, jettons, ts)"
                                " VALUES (?,?,?,datetime('now'))"
                                " ON CONFLICT(addr) DO UPDATE SET ton = ?, jettons = ?,"
                                " ts = datetime('now')", (a, repr(t), j, repr(t), j))
                            c.commit()
                        finally:
                            c.close()
                    await asyncio.to_thread(_save_now)
                if prev is not None:
                    for mint, amt in js.items():''',
    name="snapshot before notify")

sub("tg.py",
    r"                        if amt > was:\n                            await _ton_incoming\(bot, owner, wid, addr, mint, amt - was\)",
    lambda m: '                        if amt > was and not _dup("%s:%s:%d" % (addr, mint, amt)):\n'
              '                            await _ton_incoming(bot, owner, wid, addr, mint, amt - was)',
    name="jetton dedup")

sub("tg.py",
    r"                        if _d >= 1\.0:\n                            try:\n                                await notify_admins\(",
    lambda m: '                        if _d >= 1.0 and not _dup("ton:%s:%.4f" % (addr, cur)):\n'
              '                            try:\n                                await notify_admins(',
    name="ton dedup")

sub("tg.py",
    r"    try:\n        sig, out, extra = await asyncio\.to_thread\(work\)\n    except Exception as e:\n.*?kb_back\(\)\)\n        return\n",
    lambda m: '''    _err = None
    for _try in range(2):
        try:
            sig, out, extra = await asyncio.to_thread(work)
            _err = None
            break
        except Exception as e:
            _err = e
            _m = str(e).lower()
            if _try == 0 and any(k in _m for k in ("429", "rate", "timeout", "сеть", "http 5")):
                try:
                    await render(bot, chat_id, uid,
                                 "⏳ <b>сеть тормозит, повторяю</b>\\n"
                                 "<i>%s</i>" % str(e)[:80].replace("<", "&lt;"))
                except Exception:
                    pass
                await asyncio.sleep(2.0)
                continue
            break
    if _err is not None:
        await render(bot, chat_id, uid,
                     f"{em('cross','❌')} <b>Продажа не прошла</b>\\n<code>{str(_err)[:180]}</code>", kb_back())
        return
''',
    name="do_sell retry")

print("\\n--- итог: %d применено, %d провалено" % (len(done), len(failed)))
for f in failed:
    print("   не применено:", f)
sys.exit(1 if failed else 0)
