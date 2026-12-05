#!/usr/bin/env python3
"""Живой прогон TON: кошельки, покупка, продажа."""
import sys, time, traceback, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config, db
import services.ton as ton
import services.ton_trading as TT
import services.limits as L

NANO = 1_000_000_000


def main():
    cmd = sys.argv[1]
    cfg = config.load()
    c = db.connect(cfg.db_path)
    if cmd == "wallets":
        rows = c.execute(
            "SELECT w.id, w.address, w.client_id, cl.telegram_id FROM wallets w"
            " JOIN clients cl ON cl.id = w.client_id"
            " WHERE COALESCE(w.chain,'sol') = 'ton'").fetchall()
        for r in rows:
            try:
                b = ton.balance(r["address"])
            except Exception:
                b = -1.0
            try:
                mx = L.max_position(c, r["client_id"]) / NANO
                dl = L.daily_limit(c, r["client_id"]) / NANO
                used = L.daily_volume(c, r["client_id"]) / NANO
            except Exception:
                mx = dl = used = -1
            print("wid=%s tg=%s addr=%s bal=%.4f max_pos=%.4f day=%.4f/%.4f"
                  % (r["id"], r["telegram_id"], r["address"], b, mx, used, dl))
        for r in c.execute("SELECT id, wallet_id, mint, amount_raw, spent_lamports, source,"
                           " opened_at FROM positions WHERE status='open' ORDER BY id DESC LIMIT 20"):
            print("pos", tuple(r))
        return
    if cmd == "bal":
        print(TT.token_balance(ton.addr_friendly(sys.argv[2]), sys.argv[3]))
        return
    if cmd == "ton":
        print(ton.balance(sys.argv[2]))
        return
    wid = int(sys.argv[2])
    mint = sys.argv[3]
    if cmd == "buy":
        nano = int(round(float(sys.argv[4]) * NANO))
        slip = int(sys.argv[5]) if len(sys.argv) > 5 else 0
        t0 = time.time()
        try:
            r = TT.buy(c, cfg, wid, mint, nano, slip)
            print("OK %.1fs %s" % (time.time() - t0, r))
        except Exception:
            print("FAIL %.1fs" % (time.time() - t0))
            traceback.print_exc()
    elif cmd == "buycurve":
        nano = int(round(float(sys.argv[4]) * NANO))
        t0 = time.time()
        try:
            r = TT.buy_curve(c, cfg, wid, mint, nano, 0)
            print("OK %.1fs %s" % (time.time() - t0, r))
        except Exception:
            print("FAIL %.1fs" % (time.time() - t0))
            traceback.print_exc()
    elif cmd == "sell":
        pct = int(sys.argv[4])
        slip = int(sys.argv[5]) if len(sys.argv) > 5 else 0
        t0 = time.time()
        try:
            r = TT.sell_pct(c, cfg, wid, mint, pct, slip)
            print("OK %.1fs %s" % (time.time() - t0, r))
        except Exception:
            print("FAIL %.1fs" % (time.time() - t0))
            traceback.print_exc()


main()
