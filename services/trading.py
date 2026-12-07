import base64, os
from solders.transaction import VersionedTransaction
from solders.message import MessageV0
from solders.pubkey import Pubkey
from solders.hash import Hash
from solders.system_program import transfer, TransferParams
import jupiter, solana_client, wallet, vault
import services.limits as L
import services.positions as P

FEE_RESERVE = 5_000_000
WITHDRAW_RESERVE = 10_000
FEE_PCT = float(os.environ.get("FEE_PCT", "1"))
FEE_ADDRESS = os.environ.get("FEE_ADDRESS", "")

def keypair_for(conn, cfg, wallet_id: int):
    row = conn.execute("SELECT * FROM wallets WHERE id = ?", (wallet_id,)).fetchone()
    if row is None:
        raise LookupError("кошелёк не найден")
    aad = wallet.aad_for(row["client_id"], row["address"], row["derivation_index"], row["key_version"])
    phrase = vault.unseal(cfg.master_key, row["salt"], row["nonce"], row["ct"], aad).decode()
    return row, wallet.keypair_from(phrase, row["derivation_index"])

def _sign(kp, tx_b64: str):
    tx = VersionedTransaction.from_bytes(base64.b64decode(tx_b64))
    sig = kp.sign_message(bytes(tx.message))
    return VersionedTransaction.populate(tx.message, [sig])

def _submit(rpc, raw: bytes) -> str:
    signed = base64.b64encode(raw).decode()
    sim = solana_client.simulate(rpc, signed)
    if sim.get("err"):
        raise RuntimeError(f"симуляция: {sim['err']}")
    sig = solana_client.send_raw(rpc, signed)
    if not solana_client.confirm(rpc, sig):
        raise RuntimeError(f"не подтвердилась за 40с: {sig}")
    return sig

def build_buy(conn, cfg, wallet_id, mint, lamports, slippage_bps=300):
    row, kp = keypair_for(conn, cfg, wallet_id)
    q = jupiter.quote(jupiter.WSOL, mint, lamports, slippage_bps)
    tx = _sign(kp, jupiter.swap(q, row["address"]))
    return row, kp, tx, q

def inspect_buy(conn, cfg, wallet_id, mint, lamports, slippage_bps=300) -> dict:
    row, kp, tx, q = build_buy(conn, cfg, wallet_id, mint, lamports, slippage_bps)
    return _describe(row, kp, tx, int(q["outAmount"]))

def build_sell_amount(conn, cfg, wallet_id, mint, amount_raw, slippage_bps=500):
    row, kp = keypair_for(conn, cfg, wallet_id)
    q = jupiter.quote(mint, jupiter.WSOL, amount_raw, slippage_bps)
    tx = _sign(kp, jupiter.swap(q, row["address"]))
    return row, kp, tx, q

def build_sell(conn, cfg, wallet_id, mint, pct=100, slippage_bps=500):
    row, kp = keypair_for(conn, cfg, wallet_id)
    rpc = solana_client.connect(cfg.rpc_url)
    have = solana_client.token_raw_balance(rpc, row["address"], mint)
    if have == 0:
        raise RuntimeError("на кошельке нет этого токена")
    amount = have if pct >= 100 else have * pct // 100
    q = jupiter.quote(mint, jupiter.WSOL, amount, slippage_bps)
    tx = _sign(kp, jupiter.swap(q, row["address"]))
    return row, kp, tx, q, amount

def inspect_sell(conn, cfg, wallet_id, mint, pct=100, slippage_bps=500) -> dict:
    row, kp, tx, q, amount = build_sell(conn, cfg, wallet_id, mint, pct, slippage_bps)
    d = _describe(row, kp, tx, int(q["outAmount"]))
    d["amount_raw"] = amount
    return d

def _describe(row, kp, tx, out_raw: int) -> dict:
    msg = tx.message
    return {
        "payer": str(msg.account_keys[0]),
        "expected": row["address"],
        "signatures": len(tx.signatures),
        "instructions": len(msg.instructions),
        "accounts": len(msg.account_keys),
        "size": len(bytes(tx)),
        "verified": tx.signatures[0].verify(kp.pubkey(), bytes(msg)),
        "out_raw": out_raw,
        "raw": bytes(tx),
    }

def _fee(conn, cfg, row, out_lamports: int):
    if FEE_PCT <= 0 or not FEE_ADDRESS:
        return None
    amount = int(out_lamports * FEE_PCT / 100)
    if amount <= 1000:
        return None
    try:
        sig, _ = withdraw(conn, cfg, row["id"], FEE_ADDRESS, amount)
        conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                     (row["client_id"], "fee", f"{amount} {sig}"))
        conn.commit()
        return sig
    except Exception:
        return None

def _autowithdraw(conn, cfg, row, profit_lamports: int):
    if profit_lamports <= 0:
        return None
    if profit_lamports < L.autowithdraw_min(conn, row["client_id"]):
        return None
    payout = conn.execute("SELECT payout_address FROM clients WHERE id = ?",
                          (row["client_id"],)).fetchone()
    if not payout or not payout["payout_address"]:
        return None
    try:
        sig, _ = withdraw(conn, cfg, row["id"], payout["payout_address"], profit_lamports)
        return sig
    except Exception:
        return None

def buy(conn, cfg, wallet_id: int, mint: str, lamports: int, slippage_bps: int = 300):
    row, kp, tx, q = build_buy(conn, cfg, wallet_id, mint, lamports, slippage_bps)
    rpc = solana_client.connect(cfg.rpc_url)
    sol = solana_client.sol_balance(rpc, row["address"])
    if lamports + FEE_RESERVE > int(sol * solana_client.LAMPORTS):
        raise RuntimeError(f"мало SOL: есть {sol:.6f}, нужно {(lamports + FEE_RESERVE) / solana_client.LAMPORTS:.6f}")
    sig = _submit(rpc, bytes(tx))
    dec = solana_client.token_decimals(rpc, mint)
    out_raw = int(q["outAmount"])
    ep = (lamports / solana_client.LAMPORTS) / (out_raw / 10 ** dec) if out_raw else None
    _mp = P.merge_open(conn, wallet_id, mint, out_raw, lamports, dec)
    if _mp is None:
        conn.execute(
            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start, spent_lamports, spent_start,"
            " entry_price, token_decimals, status) VALUES (?,?,?,?,?,?,?,?,'open')",
            (wallet_id, mint, str(out_raw), str(out_raw), lamports, lamports, ep, dec))
    conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                 (row["client_id"], "trade.buy", f"{mint} {lamports} {sig}"))
    conn.commit()
    return sig, q

def paper_buy(conn, cfg, wallet_id: int, mint: str, lamports: int, slippage_bps: int = 300):
    row, _ = keypair_for(conn, cfg, wallet_id)
    q = jupiter.quote(jupiter.WSOL, mint, lamports, slippage_bps)
    if P.merge_open(conn, wallet_id, mint, int(q["outAmount"]), lamports) is None:
        conn.execute(
            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start, spent_lamports, spent_start,"
            " status) VALUES (?,?,?,?,?,?,'open')",
            (wallet_id, mint, str(int(q["outAmount"])), str(int(q["outAmount"])), lamports, lamports))
    conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                 (row["client_id"], "trade.buy.paper", f"{mint} {lamports}"))
    conn.commit()
    return "paper", q

def close_position(conn, cfg, position_id: int, slippage_bps: int = 500):
    pos = conn.execute("SELECT * FROM positions WHERE id = ? AND status = 'open'",
                       (position_id,)).fetchone()
    if pos is None:
        raise RuntimeError("позиция не найдена или уже закрыта")
    amount = int(pos["amount_raw"])
    if amount <= 0:
        raise RuntimeError("пустая позиция")
    row, kp, tx, q = build_sell_amount(conn, cfg, pos["wallet_id"], pos["mint"], amount, slippage_bps)
    rpc = solana_client.connect(cfg.rpc_url)
    sig = _submit(rpc, bytes(tx))
    conn.execute("UPDATE positions SET status='closed', closed_at=datetime('now') WHERE id=?",
                 (position_id,))
    conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                 (row["client_id"], "trade.close", f"{position_id} {pos['mint']} {sig}"))
    conn.commit()
    out = int(q["outAmount"])
    fee = _fee(conn, cfg, row, out)
    profit = out - int(pos["spent_lamports"])
    aw = _autowithdraw(conn, cfg, row, profit)
    return sig, q, aw, fee

def paper_close(conn, cfg, position_id: int, reason: str = "manual", slippage_bps: int = 500):
    pos = conn.execute("SELECT * FROM positions WHERE id = ? AND status = 'open'",
                       (position_id,)).fetchone()
    if pos is None:
        raise RuntimeError("позиция не найдена")
    row, _ = keypair_for(conn, cfg, pos["wallet_id"])
    amount = int(pos["amount_raw"])
    q = jupiter.quote(pos["mint"], jupiter.WSOL, amount, slippage_bps)
    out_sol = int(q["outAmount"]) / solana_client.LAMPORTS
    spent = pos["spent_lamports"] / 1e9
    pnl = (out_sol - spent) / spent * 100 if spent else 0.0
    conn.execute("UPDATE positions SET status='closed', closed_at=datetime('now') WHERE id=?",
                 (position_id,))
    conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                 (row["client_id"], f"trade.close.paper.{reason}", f"{position_id} pnl {pnl:+.2f}%"))
    conn.commit()
    return out_sol, pnl

def sell(conn, cfg, wallet_id: int, mint: str, pct: int = 100, slippage_bps: int = 500):
    row, kp, tx, q, amount = build_sell(conn, cfg, wallet_id, mint, pct, slippage_bps)
    rpc = solana_client.connect(cfg.rpc_url)
    sig = _submit(rpc, bytes(tx))
    spent = conn.execute(
        """SELECT COALESCE(SUM(spent_lamports), 0) AS s FROM positions
           WHERE wallet_id = ? AND mint = ? AND status = 'open'""",
        (wallet_id, mint)).fetchone()["s"]
    conn.execute(
        """UPDATE positions SET status = 'closed', closed_at = datetime('now')
           WHERE wallet_id = ? AND mint = ? AND status = 'open'""",
        (wallet_id, mint))
    conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                 (row["client_id"], "trade.sell", f"{mint} {amount} {sig}"))
    conn.commit()
    out = int(q["outAmount"])
    fee = _fee(conn, cfg, row, out)
    profit = out - int(spent * pct / 100)
    aw = _autowithdraw(conn, cfg, row, profit)
    return sig, q, aw, fee

def paper_sell(conn, cfg, wallet_id: int, mint: str, pct: int = 100,
               slippage_bps: int = 500, reason: str = "manual"):
    row, _ = keypair_for(conn, cfg, wallet_id)
    pos = conn.execute(
        """SELECT * FROM positions WHERE wallet_id = ? AND mint = ? AND status = 'open'""",
        (wallet_id, mint)).fetchone()
    if pos is None:
        raise RuntimeError("нет открытой позиции")
    amount = int(pos["amount_raw"]) if pct >= 100 else int(pos["amount_raw"]) * pct // 100
    q = jupiter.quote(mint, jupiter.WSOL, amount, slippage_bps)
    out_sol = int(q["outAmount"]) / solana_client.LAMPORTS
    spent = pos["spent_lamports"] / 1e9
    pnl = (out_sol - spent) / spent * 100 if spent else 0.0
    conn.execute(
        """UPDATE positions SET status = 'closed', closed_at = datetime('now')
           WHERE wallet_id = ? AND mint = ? AND status = 'open'""",
        (wallet_id, mint))
    conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                 (row["client_id"], f"trade.sell.paper.{reason}",
                  f"{mint} {out_sol:.9f} pnl {pnl:+.2f}%"))
    conn.commit()
    return out_sol, pnl

def build_withdraw(conn, cfg, wallet_id: int, to: str, lamports: int = 0):
    row, kp = keypair_for(conn, cfg, wallet_id)
    Pubkey.from_string(to)
    rpc = solana_client.connect(cfg.rpc_url)
    bal = int(solana_client.sol_balance(rpc, row["address"]) * solana_client.LAMPORTS)
    amount = lamports or max(bal - WITHDRAW_RESERVE, 0)
    if amount <= 0:
        raise RuntimeError("нечего выводить")
    if amount + WITHDRAW_RESERVE > bal:
        raise RuntimeError(f"мало SOL: есть {bal / 1e9:.6f}")
    ix = transfer(TransferParams(from_pubkey=kp.pubkey(),
                                 to_pubkey=Pubkey.from_string(to),
                                 lamports=amount))
    msg = MessageV0.try_compile(kp.pubkey(), [ix], [], Hash.from_string(solana_client.latest_blockhash(rpc)))
    sig = kp.sign_message(bytes(msg))
    return row, kp, VersionedTransaction.populate(msg, [sig]), amount

def withdraw(conn, cfg, wallet_id: int, to: str, lamports: int = 0):
    row, kp, tx, amount = build_withdraw(conn, cfg, wallet_id, to, lamports)
    sig = _submit(solana_client.connect(cfg.rpc_url), bytes(tx))
    conn.execute("INSERT INTO audit_log (client_id, action, detail) VALUES (?,?,?)",
                 (row["client_id"], "wallet.withdraw", f"{to} {amount} {sig}"))
    conn.commit()
    return sig, amount