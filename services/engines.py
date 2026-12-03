import asyncio, json, os, time
import requests

import db, solana_client
import services.trading as T
import services.rug as Rug
import services.tokeninfo as TI

PROFILES = "https://api.dexscreener.com/token-profiles/latest/v1"
SNIPE = os.path.join("data", "snipe.json")
COPY = os.path.join("data", "copy.json")
WSOL = "So11111111111111111111111111111111111111112"
RESERVE = 5_000_000

def _load(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

async def _say(bot, uid: int, text: str):
    try:
        await bot.send_message(uid, text)
    except Exception:
        pass

def _first_wallet(c, client_id: int):
    return c.execute("SELECT * FROM wallets WHERE client_id = ? ORDER BY id LIMIT 1",
                     (client_id,)).fetchone()

def _max_pos(c, client_id: int) -> int:
    r = c.execute("SELECT max_position_lamports FROM limits WHERE client_id = ?",
                  (client_id,)).fetchone()
    return r["max_position_lamports"] if r and r["max_position_lamports"] else 200_000_000

async def _buy(bot, cfg, slip, uid: int, mint: str, amount: int, tag: str) -> None:
    def work():
        c = db.connect(cfg.db_path)
        try:
            cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
            if not cl:
                return None
            w = _first_wallet(c, cl["id"])
            if not w:
                return ("nowallet",)
            amt = min(amount, _max_pos(c, cl["id"]))
            rpc = solana_client.connect(cfg.rpc_url)
            sol = solana_client.sol_balance(rpc, w["address"])
            if amt + RESERVE > int(sol * solana_client.LAMPORTS):
                return ("low", sol)
            sig, _ = T.buy(c, cfg, w["id"], mint, amt, slip)
            return ("ok", sig, amt)
        finally:
            c.close()

    try:
        res = await asyncio.to_thread(work)
    except Exception as e:
        await _say(bot, uid, f"⚠️ {tag}: сделка не прошла — {str(e)[:110]}")
        return
    if not res:
        return
    if res[0] == "nowallet":
        await _say(bot, uid, f"⚠️ {tag}: нет кошелька")
        return
    if res[0] == "low":
        await _say(bot, uid, f"⚠️ {tag}: мало SOL ({res[1]:.5f})")
        return
    sig, amt = res[1], res[2]
    link = f"https://dexscreener.com/solana/{mint}"
    if sig == "paper":
        await _say(bot, uid, f"⚡️ {tag} · бумажно {amt / solana_client.LAMPORTS:g} SOL\n{link}")
    else:
        await _say(bot, uid, f"⚡️ {tag} · {amt / solana_client.LAMPORTS:g} SOL\n{link}\n"
                             f"https://solscan.io/tx/{sig}")

# ---------------------------------------------------------------- снайпы
async def snipe_loop(bot, cfg, slip: int):
    seen: set[str] = set()
    while True:
        try:
            data = await asyncio.to_thread(_load, SNIPE)
            active = {int(k): v for k, v in data.items() if v.get("on")}
            if active:
                r = await asyncio.to_thread(lambda: requests.get(PROFILES, timeout=10))
                items = (r.json() if r.status_code == 200 else []) or []
                for it in items:
                    if it.get("chainId") != "solana":
                        continue
                    mint = it.get("tokenAddress")
                    if not mint or mint in seen:
                        continue
                    seen.add(mint)
                    if len(seen) > 4000:
                        seen = set(list(seen)[-2000:])
                    try:
                        await _snipe_mint(bot, cfg, slip, mint, active)
                    except Exception as e:
                        print("snipe item:", e)
        except Exception as e:
            print("snipe loop:", e)
        await asyncio.sleep(25)

async def _snipe_mint(bot, cfg, slip: int, mint: str, active: dict):
    info = await asyncio.to_thread(TI.fetch, mint)
    pair = info.get("pair") or {}
    liq = float((pair.get("liquidity") or {}).get("usd") or 0)
    if not pair or liq <= 0:
        return
    created = float(pair.get("pairCreatedAt") or 0) / 1000
    if created and time.time() - created > 86400:
        return
    kind, _ = TI.verdict(info)
    if kind == "bad":
        return
    for uid, u in active.items():
        if liq < int(u.get("min_liq", 8000)):
            continue
        await _buy(bot, cfg, slip, uid, mint, int(u.get("amount", 10_000_000)), "снайп")

# ---------------------------------------------------------------- копитрейдинг
_seen_sigs: dict[int, set[str]] = {}

def _new_buys(rpc, target: str, seen: set[str]) -> list[str]:
    res = rpc.call("getSignaturesForAddress", [target, {"limit": 12}])
    sigs = [s["signature"] for s in (res.get("result") or [])]
    fresh = [s for s in sigs if s not in seen]
    seen.update(sigs)
    if len(seen) > 400:
        for _ in range(len(seen) - 200):
            seen.pop()
    out = []
    for sig in fresh:
        try:
            tx = rpc.call("getTransaction",
                          [sig, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0}])
            meta = ((tx.get("result") or {}).get("meta") or {})
            pre = {(b["mint"], b.get("owner")): float(b["uiTokenAmount"]["uiAmount"] or 0)
                   for b in (meta.get("preTokenBalances") or [])}
            for b in (meta.get("postTokenBalances") or []):
                if b.get("owner") != target:
                    continue
                mint = b["mint"]
                if mint == WSOL:
                    continue
                post = float(b["uiTokenAmount"]["uiAmount"] or 0)
                if post > pre.get((mint, target), 0.0):
                    out.append(mint)
        except Exception:
            continue
    return out

async def copy_loop(bot, cfg, slip: int):
    while True:
        try:
            data = await asyncio.to_thread(_load, COPY)
            for k, v in list(data.items()):
                target = v.get("target")
                if not target:
                    continue
                uid = int(k)
                seen = _seen_sigs.setdefault(uid, set())
                first = not seen
                rpc = solana_client.connect(cfg.rpc_url)
                mints = await asyncio.to_thread(_new_buys, rpc, target, seen)
                if first or not mints:
                    continue
                pct = int(v.get("pct", 5))
                for mint in mints[:2]:
                    def size():
                        c = db.connect(cfg.db_path)
                        try:
                            cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
                            if not cl:
                                return 0
                            w = _first_wallet(c, cl["id"])
                            if not w:
                                return 0
                            sol = solana_client.sol_balance(rpc, w["address"])
                            amt = int(sol * solana_client.LAMPORTS * pct / 100) - RESERVE
                            return max(0, min(amt, _max_pos(c, cl["id"])))
                        finally:
                            c.close()
                    try:
                        amt = await asyncio.to_thread(size)
                    except Exception:
                        continue
                    if amt >= 5_000_000:
                        await _buy(bot, cfg, slip, uid, mint, amt, "копия")
        except Exception as e:
            print("copy loop:", e)
        await asyncio.sleep(20)