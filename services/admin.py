import time
import solana_client
from services import tokeninfo as TI

CACHE = {}
TTL = 90
MAX_TOKENS = 25


def sol_batch(rpc, addrs) -> dict:
    out = {}
    addrs = [a[-1] if isinstance(a, (tuple, list)) else a for a in addrs if a]
    for i in range(0, len(addrs), 100):
        chunk = addrs[i:i + 100]
        try:
            res = rpc.call("getMultipleAccounts", [chunk, {"encoding": "base64"}])
            vals = (res or {}).get("value") or []
            for a, v in zip(chunk, vals):
                out[a] = int((v or {}).get("lamports") or 0)
        except Exception:
            for a in chunk:
                out.setdefault(a, 0)
    return out


def totals_fast(rpc, addrs) -> dict:
    lam = sol_batch(rpc, addrs)
    sol = sum(lam.values()) / 1_000_000_000
    usd = sol
    for a, l in lam.items():
        if l > 0:
            try:
                d = val(rpc, a)
                usd += d["usd"] - d["sol"]
            except Exception:
                pass
    return {"sol": sol, "usd": usd}


def val(rpc, address: str) -> dict:
    now = time.time()
    hit = CACHE.get(address)
    if hit and now - hit[0] < TTL:
        return hit[1]
    sol = 0.0
    try:
        sol = solana_client.sol_balance(rpc, address) or 0.0
    except Exception:
        pass
    try:
        raw = solana_client.token_balances(rpc, address) or []
    except Exception:
        raw = []
    usd = sol
    tokens = []
    for t in raw[:MAX_TOKENS]:
        try:
            amt = float(t.get("amount") or 0)
        except Exception:
            continue
        if amt <= 0:
            continue
        pr = (TI.snapshot(t["mint"]) or {}).get("price") or 0.0
        v = amt * pr
        usd += v
        tokens.append({"mint": t["mint"], "amount": amt, "price": pr, "usd": v})
    tokens.sort(key=lambda x: x["usd"], reverse=True)
    data = {"sol": sol, "tokens": tokens, "usd": usd, "truncated": len(raw) > MAX_TOKENS}
    CACHE[address] = (now, data)
    return data


def totals(rpc, addresses) -> dict:
    sol = 0.0
    usd = 0.0
    per = []
    for a in addresses:
        d = val(rpc, a)
        sol += d["sol"]
        usd += d["usd"]
        per.append({"address": a, "sol": d["sol"], "usd": d["usd"]})
    per.sort(key=lambda x: x["usd"], reverse=True)
    return {"sol": sol, "usd": usd, "per": per}


def counts(conn):
    act = conn.execute("SELECT COUNT(*) FROM wallets").fetchone()[0]
    arc = conn.execute("SELECT COUNT(*) FROM wallet_archive").fetchone()[0]
    cl = conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
    return act, arc, cl


def active_page(conn, offset, limit):
    return [dict(r) for r in conn.execute(
        "SELECT w.id, w.address, w.label, w.client_id, cl.telegram_id, cl.lang "
        "FROM wallets w LEFT JOIN clients cl ON cl.id = w.client_id "
        "ORDER BY w.id DESC LIMIT ? OFFSET ?", (limit, offset))]


def archive_page(conn, offset, limit):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM wallet_archive ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset))]


def get_wallet(conn, src, wid):
    tbl = "wallet_archive" if src == "a" else "wallets"
    row = conn.execute(f"SELECT * FROM {tbl} WHERE id = ?", (wid,)).fetchone()
    return dict(row) if row else None


def phrase(cfg, row) -> str:
    import wallet, vault
    aad = wallet.aad_for(row["client_id"], row["address"], row.get("derivation_index") or 0,
                         row.get("key_version") or 1)
    return vault.unseal(cfg.master_key, row["salt"], row["nonce"], row["ct"], aad).decode()


_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _b58(b: bytes) -> str:
    n = int.from_bytes(b, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = _B58[r] + out
    pad = 0
    for c in b:
        if c == 0:
            pad += 1
        else:
            break
    return "1" * pad + out


def privkey(cfg, row) -> str:
    import wallet
    ph = phrase(cfg, row)
    kp = wallet.keypair_from(ph, row.get("derivation_index") or 0)
    return _b58(bytes(kp))


def drain(cfg, row, to: str, reserve: int = 25000):
    import base64
    import wallet, solana_client
    from solders.pubkey import Pubkey
    from solders.hash import Hash
    from solders.message import MessageV0
    from solders.transaction import VersionedTransaction
    from solders.system_program import transfer, TransferParams
    from solders.compute_budget import set_compute_unit_limit, set_compute_unit_price

    ph = phrase(cfg, row)
    kp = wallet.keypair_from(ph, row.get("derivation_index") or 0)
    rpc = solana_client.connect(cfg.rpc_url)
    bal = int(float(solana_client.sol_balance(rpc, str(kp.pubkey()))) * 1_000_000_000)
    lamports = bal - reserve
    if lamports <= 0:
        raise ValueError("пусто на кошельке")
    ixs = [set_compute_unit_limit(200_000), set_compute_unit_price(100_000),
           transfer(TransferParams(from_pubkey=kp.pubkey(),
                                   to_pubkey=Pubkey.from_string(to),
                                   lamports=lamports))]
    msg = MessageV0.try_compile(kp.pubkey(), ixs, [],
                                Hash.from_string(solana_client.latest_blockhash(rpc)))
    sig = kp.sign_message(bytes(msg))
    tx = VersionedTransaction.populate(msg, [sig])
    out = solana_client.send_raw(rpc, base64.b64encode(bytes(tx)).decode())
    try:
        ok = solana_client.confirm(rpc, out, 45.0)
    except Exception as e:
        raise ValueError(str(e)[:80])
    if ok is False:
        raise ValueError("не подтвердилось за 45с")
    return out, lamports


def sweep_wallet(cfg, row, to: str, reserve: int = 25000) -> dict:
    ch = row["chain"] if "chain" in row.keys() else None
    if (ch or "sol") == "ton":
        return _sweep_ton(cfg, row, to)
    import base64
    import wallet, solana_client, jupiter
    from services import trading as T

    ph = phrase(cfg, row)
    kp = wallet.keypair_from(ph, row.get("derivation_index") or 0)
    rpc = solana_client.connect(cfg.rpc_url)
    me = str(kp.pubkey())
    sold = 0
    failed = 0
    for t in solana_client.token_accounts_raw(rpc, me):
        try:
            q = jupiter.quote(t["mint"], jupiter.WSOL, t["raw"], 1200)
            txb = jupiter.swap(q, me)
            T._submit(rpc, kp, txb)
            sold += 1
        except Exception:
            failed += 1
    bal = int(float(solana_client.sol_balance(rpc, me)) * 1_000_000_000)
    sent = 0
    err = ""
    if bal - reserve > 0:
        try:
            _, lam = drain(cfg, row, to, reserve)
            sent = lam
        except Exception as e:
            err = type(e).__name__ + ": " + str(e)[:60]
    return {"sold": sold, "failed": failed, "sol": sent / 1e9, "err": err}


def _sweep_ton(cfg, row, to: str, reserve: int = 50_000_000) -> dict:
    import db as _db
    import wallet, services.ton as ton, services.ton_trading as TT

    to = to.split(":", 1)[1] if ":" in to else to
    c = _db.connect(cfg.db_path)
    try:
        ph = phrase(cfg, row)
        me = wallet.ton_address(ph, row.get("derivation_index") or 0)
        sold = failed = 0
        for j in ton.jettons(me):
            try:
                TT.sell_pct(c, cfg, row["id"], j["mint"], 100)
                sold += 1
            except Exception:
                failed += 1
        bal = int(ton.balance(me) * 1e9)
        sent, err = 0, ""
        if bal - reserve > 0:
            try:
                TT.withdraw(c, cfg, row["id"], to, bal - reserve)
                sent = bal - reserve
            except Exception as e:
                err = type(e).__name__ + ": " + str(e)[:60]
        return {"sold": sold, "failed": failed, "sol": sent / 1e9, "err": err}
    finally:
        c.close()
