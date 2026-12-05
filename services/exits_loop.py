"""Автоматические стоп/тейк по открытым TON-позициям. Порог считается от нетто-стоимости."""
import asyncio
import random

import db
import services.positions as Pos
import services.ton_trading as TT

BPS = 10_000
POLL = 5.0


def _open(conn):
    return conn.execute(
        """SELECT p.id, p.mint, p.amount_raw, p.spent_lamports, p.wallet_id,
                  w.client_id, c.telegram_id, p.token_decimals,
                  l.stop_loss_pct AS sl, l.take_profit_pct AS tp, l.trail_pct AS tr,
                  (julianday('now') - julianday(p.opened_at)) * 86400 AS age
           FROM positions p
           JOIN wallets w ON w.id = p.wallet_id
           JOIN clients c ON c.id = w.client_id
           LEFT JOIN limits l ON l.client_id = w.client_id
           WHERE p.status = 'open' AND COALESCE(w.chain, 'sol') = 'ton'"""
    ).fetchall()


def _why(spent: int, net: int, sl: float, tp: float):
    if spent <= 0 or net <= 0:
        return None
    if sl > 0 and net * 100 <= spent * (100 - sl):
        return "stop"
    if tp > 0 and net * 100 >= spent * (100 + tp):
        return "take"
    return None


def _once(cfg):
    done = []
    conn = db.connect(cfg.db_path)
    try:
        for r in _open(conn):
            sl, tp = float(r["sl"] or 0), float(r["tp"] or 0)
            why_trail = False
            if (r["age"] or 99) < 20:
                continue
            amount = int(r["amount_raw"] or 0)
            if amount <= 0:
                continue
            try:
                d = TT.bonding_data(r["mint"])
            except Exception:
                d = None
            if d is None:
                try:
                    net = int(TT.quote_sell(r["mint"], amount)["ask_units"])
                except Exception:
                    continue
                gross = net
            else:
                x, y, tax = d[1], d[3], int(d[5]) * 10
                if x <= 0 or y <= 0:
                    continue
                px = 0.0
                try:
                    _dec = int(r["token_decimals"] or 9)
                    px = (x / y) * (10 ** _dec) / 1e9
                    Pos.record_price(conn, r["mint"], px)
                    conn.commit()
                except Exception:
                    px = 0.0
                gross = x * amount // (y + amount)
                net = gross * (BPS - tax) // BPS
                tr = float(r["tr"] or 0)
                if tr > 0 and px > 0:
                    peak = float(r["peak_price"] or 0)
                    if px > peak:
                        peak = px
                        conn.execute("UPDATE positions SET peak_price = ? WHERE id = ?",
                                     (peak, r["id"]))
                        conn.commit()
                    if peak > 0 and px <= peak * (1 - tr / 100):
                        why_trail = True
            if sl <= 0 and tp <= 0 and not why_trail:
                continue
            why = "trail" if why_trail else _why(int(r["spent_lamports"] or 0), gross, sl, tp)
            if not why:
                continue
            try:
                TT.sell_pct(conn, cfg, r["wallet_id"], r["mint"], 100)
            except Exception as e:
                print("exit fail", r["mint"][:10], str(e)[:90], flush=True)
                continue
            conn.execute("UPDATE positions SET status = 'closed',"
                         " closed_at = datetime('now'), pnl_lamports = ? WHERE id = ?",
                         (int(net) - int(r["spent_lamports"] or 0), r["id"]))
            conn.commit()
            done.append((r["telegram_id"], r["mint"], why, net))
    finally:
        conn.close()
    return done


async def manage_loop(bot, cfg):
    while True:
        try:
            for uid, mint, why, net in await asyncio.to_thread(_once, cfg):
                try:
                    await bot.send_message(
                        uid,
                        ("🛑 стоп" if why == "stop" else ("\u0442\u0440\u0435\u0439\u043b" if why == "trail" else "🎯 тейк")
                        ) + f" по <code>{mint[:10]}…</code>\nвыход ≈ {net / 1e9:.6f} TON")
                except Exception:
                    pass
        except Exception as e:
            print("exit loop:", e, flush=True)
        await asyncio.sleep(POLL + random.random())
