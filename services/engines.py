import json
import os
import asyncio, json, os, time
import requests

import db
import services.ton as ton
import services.ton_trading as TT
import services.tokeninfo as TI
import services.limits as L
import services.positions as P

GECKO_NEW = "https://api.geckoterminal.com/api/v2/networks/ton/new_pools"
TONAPI = "https://tonapi.io"
SNIPE = os.path.join("data", "snipe.json")
COPY = os.path.join("data", "copy.json")
NANO = 1_000_000_000
RESERVE = 30_000_000
NATIVE_TON = "EQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAM9c"


def _save_json(path: str, data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    try:
        os.chmod(path, 0o664)
    except Exception:
        pass


def _load(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


_IC: dict = {}


def _info(mint: str) -> dict:
    hit = _IC.get(mint)
    if hit and time.time() - hit[0] < 20:
        return hit[1]
    v = TI.fetch(mint)
    if len(_IC) > 400:
        _IC.clear()
    _IC[mint] = (time.time(), v)
    return v


async def _say(bot, uid: int, text: str, kb=None):
    try:
        await bot.send_message(uid, text, reply_markup=kb)
    except Exception:
        pass


def _first_ton(c, client_id: int):
    rows = c.execute(
        "SELECT * FROM wallets WHERE client_id = ? AND COALESCE(chain, 'sol') = 'ton'",
        (client_id,)).fetchall()
    if not rows:
        return None
    if len(rows) == 1:
        return rows[0]
    best, top = rows[0], -1.0
    for r in rows:
        try:
            b = ton.balance(r["address"])
        except Exception:
            b = 0.0
        if b > top:
            best, top = r, b
    return best


def _max_pos(c, client_id: int) -> int:
    r = c.execute("SELECT max_position_lamports FROM limits WHERE client_id = ?",
                  (client_id,)).fetchone()
    return int(r["max_position_lamports"] or 0) if r and r["max_position_lamports"] else 200_000_000


_RECENT: dict = {}


def _recent_key(uid, mint: str) -> str:
    return "%s:%s" % (uid, mint) if uid else mint


def _recently_bought(mint: str, ttl: float = 180.0, uid=None) -> bool:
    now = time.time()
    for _k in [k for k, v in _RECENT.items() if v < now - ttl]:
        _RECENT.pop(_k, None)
    t = _RECENT.get(_recent_key(uid, mint))
    return bool(t and now - t < ttl)


def _mark_bought(mint: str, uid=None) -> None:
    _RECENT[_recent_key(uid, mint)] = time.time()


DIVS = "━━━━━━━━━━━━"


def _esc(v) -> str:
    return str(v or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _human(why: str) -> str:
    w = (why or "").lower()
    if "duplicate" in w or "дубликат" in w:
        return "сеть уже приняла это сообщение"
    if "мало ton" in w:
        return "не хватает TON на сделку и газ"
    if "timeout" in w or "таймаут" in w:
        return "нода не ответила вовремя"
    if "пресейл" in w:
        return "не удалось определить контракт кривой"
    if "жетоны не пришли" in w:
        return "токены не пришли, TON вернулся рефандом"
    if "лимит" in w:
        return "сработал дневной лимит"
    if "нет этого токена" in w:
        return "на кошельке нет токена"
    if "маршрут" in w:
        return "пул не даёт маршрут на такой объём"
    return (why or "причина неизвестна")[:110]


def _fail(tag: str, head: str, why: str, hint: str = "") -> str:
    title = ("Снайп деплойера не исполнен"
             if tag == "деплойер"
             else ("Копия не исполнена"
                   if tag == "копия"
                   else "Снайп не исполнен"))
    out = [f"⚠️ <b>{title}</b>", DIVS, f"🔻 <b>{_esc(head)}</b>",
           f"<i>{_esc(_human(why))}</i>"]
    if hint:
        out += [DIVS, f"💡 {_esc(hint)}"]
    return "\n".join(out)


def _one_kb(label: str, data: str):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=data)]])


def _hit_kb(mint: str, pid: int):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CopyTextButton
    rows = [[InlineKeyboardButton(text="📈 график",
                                  url="https://dexscreener.com/ton/%s" % mint),
             InlineKeyboardButton(text="🃏 карточка", callback_data="res:%s" % mint)],
            [InlineKeyboardButton(text="📋 адрес",
                                  copy_text=CopyTextButton(text=mint))]]
    if pid:
        rows.append([InlineKeyboardButton(text="📊 позиция", callback_data="pr:%d" % pid)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _hit_text(tag: str, mint: str, amt: int, info: dict, sig: str,
              src: str = "", tax: int = 0) -> str:
    pair = info.get("pair") or {}
    sym = _esc(info.get("symbol") or "?")[:24]
    name = _esc(info.get("name") or "")[:48]
    if tag == "деплойер":
        head = "🚀 <b>СНАЙП ДЕПЛОЙЕРА</b>"
    elif tag == "снайп":
        head = "🎯 <b>снайп</b>"
    else:
        head = "📡 <b>копия сделки</b>"
    out = [head, DIVS,
           f"💎 <b>{sym}</b>" + (f" · <i>{name}</i>" if name else ""),
           f"<code>{mint}</code>", DIVS]
    if tag == "деплойер" and src:
        out.append("👤 <b>деплойер</b> "
                   "<a href=\"https://tonviewer.com/%s\"><code>%s\u2026%s</code></a>"
                   % (src, src[:12], src[-4:]))
        out.append(DIVS)
    if pair:
        out.append(f"цена <b>${TI.price(pair.get('priceUsd'))}</b>")
        liq = (pair.get("liquidity") or {}).get("usd")
        if liq:
            out.append(f"ликвидность <b>${TI.compact(liq)}</b>")
    out.append(f"вход <b>{amt / NANO:g} TON</b>")
    if tax:
        out.append(f"налог на выход <b>{tax / 100:g}%</b>")
    if tag == "деплойер":
        out.append("<i>минт от кошелька-деплойера, вход по сигналу</i>")
    elif tag == "копия":
        out.append("<i>сделка целевого кошелька повторена</i>")
    else:
        out.append("<i>свежий пул, следи за ценой</i>")
    out.append(DIVS)
    if tag in ("снайп", "деплойер"):
        out.append("<i>газ сети: 0.05 TON на вход, 0.06 на выход</i>")
    if sig:
        out.append(f'<a href="https://tonviewer.com/message/{sig}">транзакция</a>')
    return "\n".join(out)


async def _buy_ton(bot, cfg, uid: int, mint: str, nano: int, tag: str,
                   liq: float = 0.0, dex: str = "", src: str = "",
                   tax: int = 0) -> None:
    def work():
        nonlocal dex
        c = db.connect(cfg.db_path)
        try:
            cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
            if not cl:
                return None
            w = _first_ton(c, cl["id"])
            if not w:
                return ("nowallet",)
            amt = min(int(nano), _max_pos(c, cl["id"]))
            if amt <= 0:
                return None
            if _recently_bought(mint, uid=uid):
                return ("dup",)
            _mark_bought(mint, uid=uid)
            _mark_bought(mint)
            try:
                bal = _bal_cached(w["id"], w["address"])
            except Exception:
                return ("low", 0.0)
            if amt + max(RESERVE, 250_000_000) > bal:
                return ("low", bal / NANO)
            try:
                L.check_daily(c, cl["id"], amt)
            except Exception as e:
                return ("limit", str(e)[:90])
            slip = 1000 if liq and liq < 1000 else 500
            if amt < 50_000_000:
                slip = max(slip, 2500)
            try:
                base = TT.token_balance(w["address"], mint)
            except Exception:
                base = 0
            _vn = TT._venue(mint)
            print("buy", _vn or "?", mint[:10], amt, flush=True)
            if _vn == "presale" or (_vn == "" and dex == "stonks-pump"):
                r = TT.buy_curve(c, cfg, w["id"], mint, amt, slip, quick=True)
            elif _vn == "dedust":
                r = TT.buy_dedust(c, cfg, w["id"], mint, amt, slip, quick=True)
            else:
                omni = False
                for _try in range(3):
                    try:
                        TT.quote_buy(mint, amt, slip)
                        break
                    except Exception as e:
                        msg = str(e)
                        if "1010" in msg:
                            omni = True
                            break
                        if "внешнем DEX" in msg or "занят" in msg:
                            omni = True
                            break
                        if "1015" in msg and amt > 3_000_000:
                            amt = amt // 2
                            continue
                        if _try >= 2:
                            return ("skip", msg[:70])
                print("buy", "omni" if omni else "ston", mint[:10], amt, flush=True)
                if omni:
                    try:
                        r = TT.buy_omni(c, cfg, w["id"], mint, amt, slip)
                    except Exception as e:
                        why = (str(e) or repr(e))[:60]
                        print("omni fail, ston fallback", mint[:10], why, flush=True)
                        try:
                            r = TT.buy(c, cfg, w["id"], mint, amt, slip, quick=True, have_hint=bal)
                        except Exception as e2:
                            try:
                                TT.bonding_data(mint)
                                r = TT.buy_curve(c, cfg, w["id"], mint, amt, slip, quick=True)
                            except Exception:
                                return ("skip", "omni: %s / ston: %s"
                                        % (why, (str(e2) or repr(e2))[:50]))
                else:
                    r = TT.buy(c, cfg, w["id"], mint, amt, slip, quick=True, have_hint=bal)
            got = int(r.get("filled") or r.get("out_raw") or 0)
            _mp = P.merge_open(c, w["id"], mint, got, amt)
            if _mp is None:
                c.execute(
                    "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                    " spent_lamports, spent_start, status, source, source_addr)"
                    " VALUES (?,?,?,?,?,?,'open',?,?)",
                    (w["id"], mint, got, got, amt, amt, tag, src))
                c.commit()
                pid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
            else:
                c.execute("UPDATE positions SET source=?, source_addr=? WHERE id=?",
                          (tag, src, _mp))
                c.commit()
                pid = _mp
            _bal_drop(w["id"])
            return ("ok", r.get("hash") or r["wallet"], amt, pid, base, mint, w["address"])
        finally:
            c.close()

    try:
        res = await asyncio.to_thread(work)
    except Exception as e:
        why = str(e) or repr(e)
        print("buy fail", mint[:10], why[:160], flush=True)
        await _say(bot, uid, _fail(tag, "сделка не прошла", why,
                                   "проверь баланс и повтори"),
                   _one_kb("меню", "m:main"))
        return
    if not res:
        return
    if res[0] == "nowallet":
        await _say(bot, uid, _fail(tag, "нет TON-кошелька",
                                   "кошелёк не подключён",
                                   "заведи кошелёк в разделе «Мои кошельки»"),
                   _one_kb("кошельки", "m:wal"))
        return
    if res[0] == "low":
        await _say(bot, uid, _fail(tag, "мало TON",
                                   f"на балансе {res[1]:.4f}, нужно {int(nano) / NANO:g} + газ",
                                   "пополни кошелёк и включи копирование заново"),
                   _one_kb("кошельки", "m:wal"))
        return
    if res[0] == "limit":
        await _say(bot, uid, _fail(tag, "лимит не пускает", res[1],
                                   "подними дневной лимит в разделе «Лимиты»"),
                   _one_kb("лимиты", "m:lim"))
        return
    if res[0] == "skip":
        print("skip", mint, res[1])
        return
    if res[0] == "dup":
        return
    sig, amt = res[1], res[2]
    pid = res[3] if len(res) > 3 else 0
    info = {}
    try:
        info = await asyncio.to_thread(_info, mint)
    except Exception:
        pass
    await _say(bot, uid, _hit_text(tag, mint, amt, info, sig, src, tax), _hit_kb(mint, pid))
    if len(res) > 6:
        asyncio.create_task(_confirm(bot, cfg, uid, pid, res[6], res[5], res[4]))


async def _confirm(bot, cfg, uid: int, pid: int, addr: str, mint: str, base: int):
    def poll():
        best = 0
        same = 0
        for _ in range(30):
            time.sleep(2)
            try:
                v = TT.token_balance(addr, mint) - base
            except Exception:
                v = 0
            if v <= 0:
                try:
                    _m = ton.addr_friendly(mint)
                    for _j in ton.jettons(addr):
                        if ton.addr_friendly(_j["mint"]) == _m:
                            _alt = int(_j["amount"]) - base
                            if _alt > v:
                                v = _alt
                            break
                except Exception:
                    pass
            if v > best:
                best, same = v, 0
            elif best > 0 and v == best:
                same += 1
                if same >= 2:
                    return best
        return best

    got = await asyncio.to_thread(poll)

    def upd(v):
        c = db.connect(cfg.db_path)
        try:
            if v > 0:
                c.execute("UPDATE positions SET amount_raw = ?, amount_start = ? WHERE id = ?",
                          (v, v, pid))
            else:
                c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now')"
                          " WHERE id = ?", (pid,))
            c.commit()
        finally:
            c.close()

    await asyncio.to_thread(upd, got)
    if got <= 0:
        await _say(bot, uid, ("⚠️ <code>%s</code> токены не пришли, позиция закрыта") % mint[:8],
                   _one_kb("меню", "m:main"))


TONCENTER_TX = "https://toncenter.com/api/v3/transactions"
PUMP_MASTER = "0:A35F5CA51041DC966A8DA5B9ACB9E661E2464CB6F75485166E2CB70043050E23"


def _pump_feed() -> list[dict]:
    """Новые токены stonks.pump: исходящие деплои мастера — адреса новых минтинтов."""
    try:
        r = requests.get(TONCENTER_TX,
                         params={"account": PUMP_MASTER, "limit": 20, "sort": "desc"},
                         timeout=8, headers={"Accept": "application/json"})
        if r.status_code != 200:
            print("pump feed", r.status_code, flush=True)
            return []
        rows = (r.json() or {}).get("transactions") or []
    except Exception as e:
        print("pump feed:", repr(e)[:80], flush=True)
        return []
    out, dedup = [], set()
    for t in rows:
        for o in t.get("out_msgs") or []:
            d = o.get("destination") or {}
            raw = d.get("address") if isinstance(d, dict) else d
            if not raw or raw in dedup:
                continue
            dedup.add(raw)
            try:
                mint = ton.addr_friendly(raw)
            except Exception:
                continue
            if not mint or mint == NATIVE_TON:
                continue
            out.append({"mint": mint, "liq": 0.0, "dex": "stonks-pump",
                        "born": int(t.get("now") or 0)})
    return out


_GECKO_C = {"ts": 0.0, "rows": [], "block": 0.0}


def _gecko_rows() -> list:
    now = time.time()
    if now < _GECKO_C["block"] or now - _GECKO_C["ts"] < 40:
        return _GECKO_C["rows"]
    try:
        r = requests.get(GECKO_NEW, params={"page": 1}, timeout=10,
                         headers={"Accept": "application/json"})
        if r.status_code == 429:
            _GECKO_C["block"] = now + 90
            return _GECKO_C["rows"]
        if r.status_code != 200:
            return _GECKO_C["rows"]
        _GECKO_C["rows"] = ((r.json() or {}).get("data")) or []
        _GECKO_C["ts"] = now
        return _GECKO_C["rows"]
    except Exception:
        return _GECKO_C["rows"]


async def _new_pools() -> list[dict]:
    feed = await asyncio.to_thread(_pump_feed)
    rows = await asyncio.to_thread(_gecko_rows)
    out = list(feed)
    seen = {p["mint"] for p in out}
    for p in rows:
        at = p.get("attributes") or {}
        rel = (((p.get("relationships") or {}).get("base_token") or {}).get("data")) or {}
        tid = rel.get("id") or ""
        if "_" not in tid:
            continue
        mint = tid.split("_", 1)[1]
        if mint == NATIVE_TON or mint in seen:
            continue
        seen.add(mint)
        born = 0
        try:
            from datetime import datetime, timezone
            born = int(datetime.strptime(str(at.get("pool_created_at") or ""),
                                         "%Y-%m-%dT%H:%M:%SZ")
                       .replace(tzinfo=timezone.utc).timestamp())
        except Exception:
            born = 0
        _dx = ((((p.get("relationships") or {}).get("dex") or {}).get("data")) or {}).get("id") or ""
        out.append({"mint": mint, "liq": float(at.get("reserve_in_usd") or 0),
                    "dex": _dx, "born": born})
    return out

def _has_open(cfg, uid: int, mint: str) -> bool:
    c = db.connect(cfg.db_path)
    try:
        cl = c.execute("SELECT id FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        if not cl:
            return False
        r = c.execute("SELECT 1 FROM positions WHERE status = 'open' AND mint = ?"
                      " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)"
                      " LIMIT 1", (mint, cl["id"])).fetchone()
        return bool(r)
    finally:
        c.close()


MAX_OPEN = 8


def _open_count(cfg, uid: int) -> int:
    c = db.connect(cfg.db_path)
    try:
        cl = c.execute("SELECT id FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        if not cl:
            return 0
        return c.execute(
            "SELECT COUNT(*) FROM positions WHERE status = 'open'"
            " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)",
            (cl["id"],)).fetchone()[0]
    finally:
        c.close()


def _gates(cfg, uid: int, mint: str):
    c = db.connect(cfg.db_path)
    try:
        cl = c.execute("SELECT id FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        if not cl:
            return False, 0
        ho = c.execute("SELECT 1 FROM positions WHERE status = 'open' AND mint = ?"
                       " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)"
                       " LIMIT 1", (mint, cl["id"])).fetchone()
        oc = c.execute("SELECT COUNT(*) FROM positions WHERE status = 'open'"
                       " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)",
                       (cl["id"],)).fetchone()[0]
        return bool(ho), int(oc or 0)
    finally:
        c.close()


def _same_addr(a, b) -> bool:
    try:
        return ton.raw(a) == ton.raw(b)
    except Exception:
        return (a or "") == (b or "")


def _spent(acts: list, tgt: str) -> bool:
    for a in acts:
        if a.get("JettonSwap"):
            return True
        src = (((a.get("JettonTransfer") or {}).get("sender") or {}).get("address")) or ""
        if not src:
            continue
        try:
            if _same_addr(src, tgt):
                return True
        except Exception:
            continue
    return False


import random

_sem = asyncio.Semaphore(4)
_bal_cache: dict[int, tuple[int, float]] = {}


def _bal_cached(wid: int, addr: str, ttl: float = 5.0) -> int:
    hit = _bal_cache.get(wid)
    if hit and time.time() - hit[1] < ttl:
        return hit[0]
    b = int(ton.balance(addr) * NANO)
    _bal_cache[wid] = (b, time.time())
    return b


def _bal_drop(wid: int) -> None:
    _bal_cache.pop(wid, None)


async def _guarded(*a, **kw):
    async with _sem:
        return await _buy_ton(*a, **kw)


_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEP = os.path.join(_ROOT, "data", "snipe_dep.json")
HOT: dict[str, float] = {}
HOTS: dict[str, float] = {}
HOTD: dict[str, str] = {}


async def dep_loop(bot, cfg, slip: int):
    while True:
        try:
            data = await asyncio.to_thread(_load, DEP)
            for _u, items in (data or {}).items():
                for it in items or []:
                    if not isinstance(it, dict) or not it.get("on", 1):
                        continue
                    a = (it.get("a") or "").strip()
                    if not a:
                        continue
                    try:
                        d = await asyncio.to_thread(
                            ton._get, "/v2/accounts/%s/events" % ton.raw(a), {"limit": 30}, 5, 0)
                    except Exception as _e:
                        print("dep fail", a[:10], _e)
                        continue
                    for e in (d or {}).get("events") or []:
                        for act in e.get("actions") or []:
                            if act.get("type") != "JettonMint":
                                continue
                            jm = act.get("JettonMint") or {}
                            j = ((jm.get("jetton") or {}).get("address")) or ""
                            if not j:
                                continue
                            try:
                                mnt = ton.addr_friendly(j)
                            except Exception:
                                continue
                            if mnt in HOTS:
                                continue
                            _ts = float(e.get("timestamp") or 0) or time.time()
                            HOTS[mnt] = _ts
                            HOTD[mnt] = a
                            HOT[mnt] = time.time() + 240
            _n = time.time()
            for _k in [k for k, v in HOT.items() if v < _n - 600]:
                HOT.pop(_k, None)
                HOTD.pop(_k, None)
        except Exception as e:
            print("dep loop:", e)
        await asyncio.sleep(6 + random.random() * 2)


async def snipe_loop(bot, cfg, slip: int):
    try:
        await asyncio.to_thread(TT.quote_buy,
                                "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT",
                                30_000_000, 300)
        print("router probe ok")
    except Exception as e:
        print("router probe fail:", e)
    seen: dict[str, float] = {}
    bought: set[str] = set()
    while True:
        try:
            data = await asyncio.to_thread(_load, SNIPE)
            active = {}
            for _k, _v in (data or {}).items():
                try:
                    _kk = int(_k)
                except Exception:
                    continue
                if isinstance(_v, dict) and _v.get("on"):
                    active[_kk] = _v
            try:
                _dd = await asyncio.to_thread(_load, DEP) or {}
            except Exception:
                _dd = {}
            for _k, _it in _dd.items():
                try:
                    _u = int(_k)
                except Exception:
                    continue
                if _u in active:
                    continue
                if any(isinstance(x, dict) and x.get("on", 1) for x in (_it or [])):
                    _u0 = data.get(str(_u)) or {}
                    active[_u] = {
                        "amount": int(_u0.get("amount") or 10_000_000),
                        "min_liq": int(_u0.get("min_liq") or 300),
                        "mode": _u0.get("mode") or "fix",
                        "pct": int(_u0.get("pct") or 5),
                        "max_open": int(_u0.get("max_open") or 0),
                        "max_tax": int(_u0.get("max_tax", 100)),
                        "max_age": int(_u0.get("max_age") or 1800)}
            print("snipe: active", len(active), "users")
            if active:
                _pools = await _new_pools()
                print("snipe: pools", len(_pools), "users", len(active),
                      "first", _pools[0]["mint"][:8] if _pools else "-")
                _have = {p["mint"] for p in _pools}
                _n0 = time.time()
                for _hm, _exp in list(HOT.items()):
                    if _exp > _n0:
                        _pools.insert(0, {"mint": _hm, "liq": 0,
                                          "born": HOTS.get(_hm) or _n0,
                                          "dex": "hot"})
                _age = max([int((v or {}).get("max_age") or 600)
                            for v in active.values()] or [600])
                for p in _pools:
                    mint = p["mint"]
                    now = time.time()
                    if mint in bought:
                        continue
                    born = seen.get(mint) or p.get("born") or now
                    if now - born > _age:
                        continue
                    seen[mint] = born
                    if len(seen) > 4000:
                        for _k in sorted(seen, key=seen.get)[:2000]:
                            seen.pop(_k, None)
                    _tax = 0
                    try:
                        _bd = await asyncio.to_thread(TT.bonding_data, mint)
                        _tax = int(_bd[5])
                    except Exception as _e:
                        _dx = (p.get("dex") or "")
                        print("snipe skip bd", mint[:8], _dx, str(_e)[:50])
                        if _dx != "hot" and "ston" not in _dx:
                            continue
                    try:
                        info = await asyncio.to_thread(_info, mint)
                        pair = info.get("pair") or {}
                        liq = float((pair.get("liquidity") or {}).get("usd") or 0) or p["liq"]
                        if pair:
                            kind, _wl = TI.verdict(info)
                            if kind == "bad":
                                _bl = [x for x in _wl
                                       if "чёрн" in x or "honeypot" in x.lower()]
                                if _bl:
                                    print("snipe skip verdict", mint[:8], _bl[0])
                                    continue
                        if _recently_bought(mint):
                            print("snipe skip recent", mint[:8])
                            continue
                        jobs = []
                        for uid, u in active.items():
                            if liq and liq < int(u.get("min_liq", 300)):
                                print("snipe skip liq", mint[:8], int(liq),
                                      "<", int(u.get("min_liq", 300)))
                                continue
                            _mt = int(u.get("max_tax", 0))
                            if _tax > _mt:
                                print("snipe skip tax", mint[:8], _tax, ">", _mt)
                                continue
                            _ho, _oc = await asyncio.to_thread(_gates, cfg, uid, mint)
                            if _ho:
                                print("snipe skip open", mint[:8])
                                continue
                            _cap = int(u.get("max_open") or 0)
                            if _cap and _oc >= _cap:
                                continue
                            _m = u.get("mode") or "fix"
                            _v = (int(u.get("amount") or 10_000_000) if _m == "fix"
                                  else max(1, int(u.get("pct", 5))))
                            _amt = await asyncio.to_thread(_size_from, cfg, uid, _m, _v)
                            if _amt < 5_000_000:
                                print("snipe skip amt", mint[:8], _amt)
                                continue
                            _dep = HOTD.get(mint) or ""
                            jobs.append(_guarded(bot, cfg, uid, mint, _amt,
                                                 "деплойер" if _dep else "снайп",
                                                 liq, p.get("dex", ""), _dep, _tax))
                        if jobs:
                            print("snipe buy", mint[:8], len(jobs))
                            bought.add(mint)
                            if len(bought) > 3000:
                                bought.clear()
                            _res = await asyncio.gather(*jobs, return_exceptions=True)
                            for _x in _res:
                                if isinstance(_x, Exception):
                                    print("snipe buy ERR", mint[:8], type(_x).__name__, str(_x)[:90])
                            if all(isinstance(_x, Exception) for _x in _res):
                                bought.discard(mint)
                    except Exception as e:
                        print("snipe item:", e)
        except Exception as e:
            print("snipe loop:", e)
        await asyncio.sleep(4 + random.random())


_seen_ev: dict[int, set[str]] = {}
_seen_tgt: dict[int, str] = {}
_seen_cur: dict[int, dict] = {}


_PRESALE_MINT = os.path.join("data", "presale_mint.json")


def _mint_by_presale(contract: str, tgt: str) -> str:
    """Минт по контракту пресейла: ищем jetton-перевод обратно на цель."""
    cache = _load(_PRESALE_MINT)
    hit = cache.get(contract)
    if hit:
        return hit
    try:
        d = ton._get(f"/v2/accounts/{ton.raw(contract)}/events", params={"limit": 20}) or {}
    except Exception:
        return ""
    for e in d.get("events") or []:
        for a in e.get("actions") or []:
            jt = a.get("JettonTransfer") or {}
            m = ((jt.get("jetton") or {}).get("address")) or ""
            rc = ((jt.get("recipient") or {}).get("address")) or ""
            if not m or not rc:
                continue
            try:
                if ton.raw(rc) != ton.raw(tgt):
                    continue
            except Exception:
                continue
            try:
                out = ton.addr_friendly(m)
            except Exception:
                continue
            cache[contract] = out
            _save_json(_PRESALE_MINT, cache)
            return out
    return ""


_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CURSOR = os.path.join(_ROOT, "data", "copy_cursor.json")


def _cur_all() -> dict:
    try:
        with open(CURSOR, "r", encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:
        return {}


def _cur_put(key: str, target: str, cur: dict, seen: set) -> None:
    try:
        d = _cur_all()
        d[key] = {"target": target, "lt": int(cur.get("lt") or 0),
                       "seen": list(seen)[-50:]}
        p = CURSOR + ".tmp"
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(p, CURSOR)
    except Exception:
        pass


async def _ton_buys(addr: str, seen: set[str], cursor: dict) -> list[str]:
    def get():
        return ton._get(f"/v2/accounts/{ton.raw(addr)}/events", params={"limit": 20}) or {}

    try:
        d = await asyncio.to_thread(get)
    except Exception as e:
        print("copy http", repr(e)[:70], flush=True)
        return []
    evs = d.get("events") or []
    base = int(cursor.get("lt") or 0)
    if evs:
        top = max(int(e.get("lt") or 0) for e in evs)
        if top > base:
            cursor["lt"] = top
    out = []
    budget = 3
    for e in evs:
        lt = int(e.get("lt") or 0)
        if base and lt <= base:
            continue
        eid = e.get("event_id")
        if not eid or eid in seen:
            continue
        seen.add(eid)
        acts = e.get("actions") or []
        if not _spent(acts, addr):
            continue
        for a in acts:
            js = a.get("JettonSwap") or {}
            if js.get("ton_in"):
                m = ((js.get("jetton_master_out") or {}).get("address")) or ""
                if m:
                    try:
                        out.append(ton.addr_friendly(m))
                    except Exception:
                        pass
                continue
            tt = a.get("TonTransfer") or {}
            src = ((tt.get("sender") or {}).get("address")) or ""
            dst = tt.get("recipient") or {}
            if not src or dst.get("is_wallet", True):
                continue
            try:
                if ton.raw(src) != ton.raw(addr):
                    continue
            except Exception:
                continue
            if budget <= 0:
                continue
            budget -= 1
            m = await asyncio.to_thread(_mint_by_presale, dst.get("address") or "", addr)
            if m:
                out.append(m)
    if len(seen) > 400:
        for _ in range(len(seen) - 200):
            seen.pop()
    return out


def _copy_items(v: dict) -> list[dict]:
    out = []
    for it in (v.get("items") or []):
        t = (it.get("t") or "").strip()
        if t:
            out.append({"t": t, "on": 1 if it.get("on", 1) else 0})
    if not out and (v.get("target") or "").strip():
        out.append({"t": v["target"].strip(), "on": 1})
    return out



def _size_from(cfg, uid: int, mode: str, val: int, cap: bool = True) -> int:
    """Размер входа в нано TON: fix — val уже в нано, pct — val процентов свободного баланса."""
    if mode != "pct":
        return int(val)
    c = db.connect(cfg.db_path)
    try:
        cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        if not cl:
            return 0
        w = _first_ton(c, cl["id"])
        if not w:
            return 0
        bal = _bal_cached(w["id"], w["address"])
        res = min(RESERVE, bal // 4)
        amt = int(max(0, bal - res) * max(1, min(100, int(val))) / 100)
        if cap:
            amt = min(amt, _max_pos(c, cl["id"]))
        return max(0, amt)
    finally:
        c.close()

async def copy_loop(bot, cfg, slip: int):
    while True:
        try:
            data = await asyncio.to_thread(_load, COPY)
            for k, v in list(data.items()):
                uid = int(k)
                _mode = v.get("mode") or "pct"
                _val = (int(v.get("amount") or 0) if _mode == "fix"
                        else max(1, int(v.get("pct", 5))))
                for it in _copy_items(v):
                    if not it["on"]:
                        continue
                    target = it["t"]
                    key = "%d:%s" % (uid, target)
                    saved = await asyncio.to_thread(_cur_all)
                    st = saved.get(key) or {}
                    if not st:
                        old = saved.get(str(uid)) or {}
                        if (old.get("target") or "") == target:
                            st = old
                    cur = {"lt": int(st.get("lt") or 0)}
                    seen = set(st.get("seen") or [])
                    first = not seen and not cur["lt"]
                    mints = await _ton_buys(target, seen, cur)
                    await asyncio.to_thread(_cur_put, key, target, cur, seen)
                    print("copy", target[:8], len(mints), flush=True)
                    if first:
                        await _say(bot, uid, ("👀 слежу за <code>%s…</code>" + chr(10)
                                              + "<i>в истории %d покупок, жду следующую</i>")
                                   % (target[:8], len(mints)))
                        continue
                    if not mints:
                        continue

                    def size():
                        c = db.connect(cfg.db_path)
                        try:
                            cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
                            if not cl:
                                return 0
                            w = _first_ton(c, cl["id"])
                            if not w:
                                return 0
                            bal = _bal_cached(w["id"], w["address"])
                            res = min(RESERVE, bal // 4)
                            if _mode == "fix":
                                amt = int(_val)
                            else:
                                amt = int(max(0, bal - res) * _val / 100)
                            print("copy size", uid, "mode", _mode, "bal", bal, "val", _val,
                                  "amt", amt, flush=True)
                            return max(0, min(amt, _max_pos(c, cl["id"])))
                        finally:
                            c.close()

                    try:
                        amt = await asyncio.to_thread(size)
                    except Exception:
                        continue
                    if amt < 1_000_000:
                        print("copy skip amt", amt, flush=True)
                        continue
                    for mint in mints[:3]:
                        if _recently_bought(mint, uid=uid):
                            continue
                        if await asyncio.to_thread(_has_open, cfg, uid, mint):
                            continue
                        await _buy_ton(bot, cfg, uid, mint, amt, "копия", src=target)
        except Exception as e:
            print("copy loop:", e)
        await asyncio.sleep(4 + random.random())
