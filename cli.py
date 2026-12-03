import argparse, getpass, sys, time
import config, db, solana_client, jupiter
import services.wallets as W
import services.balances as B
import services.pricing as P
import services.limits as L
import services.positions as Pos
import services.rug as Rug
import services.trading as T

def _phrase() -> str:
    return getpass.getpass("Сид-фраза (ввод скрыт): ")

def _snapshot(conn, cfg, address: str) -> dict:
    try:
        return B.snapshot(solana_client.connect(cfg.rpc_url), address)
    except Exception as e:
        return {"sol": None, "tokens": [], "warnings": [f"RPC недоступен: {e}"]}

def _show_dry(info: dict) -> None:
    print(f"плательщик: {info['payer']}")
    print(f"совпадает с кошельком: {info['payer'] == info['expected']}")
    print(f"подписей: {info['signatures']}, инструкций: {info['instructions']}, аккаунтов: {info['accounts']}")
    print(f"размер: {info['size']} байт")
    print(f"подписи валидны: {info['verified']}")
    print(f"ожидается: {info['out_raw']} raw")

def _close(conn, cfg, a, mint: str, reason: str) -> None:
    if a.paper:
        out_sol, pnl = T.paper_sell(conn, cfg, a.wallet, mint, 100, 500, reason)
        print(f"  paper закрыто {out_sol:.9f} SOL, pnl {pnl:+.4f}%")
    else:
        sig, _, aw = T.sell(conn, cfg, a.wallet, mint, 100, 500)
        print(f"  закрыто: {sig}")
        if aw:
            print(f"  автовывод: {aw}")

def main() -> int:
    cfg = config.load()
    p = argparse.ArgumentParser(prog="cli")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("import")
    s.add_argument("--client", type=int, required=True)
    s.add_argument("--label", required=True)
    s.add_argument("--index", type=int, default=0)
    sub.add_parser("list").add_argument("--client", type=int, required=True)
    s = sub.add_parser("info"); s.add_argument("--wallet", type=int, required=True)
    s = sub.add_parser("price"); s.add_argument("--mint", required=True)
    s = sub.add_parser("buy")
    s.add_argument("--wallet", type=int, required=True)
    s.add_argument("--mint", required=True)
    s.add_argument("--sol", type=float, required=True)
    s.add_argument("--slip", type=int, default=300)
    s.add_argument("--dry", action="store_true")
    s.add_argument("--paper", action="store_true")
    s.add_argument("--force", action="store_true")
    s = sub.add_parser("sell")
    s.add_argument("--wallet", type=int, required=True)
    s.add_argument("--mint", required=True)
    s.add_argument("--pct", type=int, default=100)
    s.add_argument("--slip", type=int, default=300)
    s.add_argument("--dry", action="store_true")
    s.add_argument("--paper", action="store_true")
    s = sub.add_parser("check")
    s.add_argument("--wallet", type=int, required=True)
    s.add_argument("--sl", type=float, default=25.0)
    s.add_argument("--tp", type=float, default=0.0)
    s.add_argument("--paper", action="store_true")
    s = sub.add_parser("watch")
    s.add_argument("--wallet", type=int, required=True)
    s.add_argument("--sl", type=float, default=25.0)
    s.add_argument("--tp", type=float, default=50.0)
    s.add_argument("--interval", type=int, default=30)
    s.add_argument("--paper", action="store_true")
    s = sub.add_parser("withdraw")
    s.add_argument("--wallet", type=int, required=True)
    s.add_argument("--to", required=True)
    s.add_argument("--sol", type=float, default=0)
    s.add_argument("--dry", action="store_true")
    s = sub.add_parser("positions"); s.add_argument("--wallet", type=int, required=True)
    s = sub.add_parser("reveal"); s.add_argument("--wallet", type=int, required=True)

    a = p.parse_args()
    with db.connect(cfg.db_path) as conn:
        if a.cmd == "import":
            phrase = _phrase()
            pv = W.preview(conn, phrase, a.index)
            print(f"путь:   {pv['path']}")
            print(f"адрес:  {pv['address']}")
            if pv["already_imported"]:
                print("! этот адрес уже импортирован"); return 1
            snap = _snapshot(conn, cfg, pv["address"])
            print(f"баланс: {snap['sol']} SOL, токенов: {len(snap['tokens'])}")
            for w in snap["warnings"]:
                print(f"! {w}")
            print()
            if input("Адрес совпадает? [y/N] ").strip().lower() != "y":
                print("отменено"); return 1
            wid = W.confirm(conn, cfg, a.client, phrase, pv["address"], a.label, a.index)
            print(f"импортирован wallet_id={wid}")
        elif a.cmd == "list":
            for w in W.list_for(conn, a.client):
                print(f"{w['id']}\t{w['label']}\t{w['address']}\t{w['verified_at']}")
        elif a.cmd == "info":
            row = conn.execute("SELECT address FROM wallets WHERE id = ?", (a.wallet,)).fetchone()
            if row is None:
                print("кошелёк не найден"); return 1
            snap = _snapshot(conn, cfg, row["address"])
            print(f"SOL: {snap['sol']}")
            for t in snap["tokens"]:
                print(f"{t['mint']}\t{t['amount']}")
            for w in snap["warnings"]:
                print(f"! {w}")
        elif a.cmd == "price":
            rpc = solana_client.connect(cfg.rpc_url)
            try:
                pv = P.buy_preview(rpc, a.mint, 10_000_000)
                print(f"0.01 SOL -> {pv['out_tokens']:.4f} токена")
                per = 0.01 / pv["out_tokens"] if pv["out_tokens"] else 0.0
                print(f"цена: {per:.3e} SOL за токен")
                print(f"impact: {pv['price_impact_pct']:.2f}%")
                print(f"маршрут: {' > '.join(pv['hops'])}")
            except jupiter.JupiterError as e:
                print(f"Jupiter: {e}"); return 1
        elif a.cmd == "buy":
            row = conn.execute("SELECT * FROM wallets WHERE id = ?", (a.wallet,)).fetchone()
            if row is None:
                print("кошелёк не найден"); return 1
            lamports = int(round(a.sol * solana_client.LAMPORTS))
            try:
                L.check_daily(conn, row["client_id"], lamports)
            except ValueError as e:
                print(f"! {e}"); return 1
            if lamports > L.max_position(conn, row["client_id"]):
                print("! больше лимита на позицию"); return 1
            if not a.force:
                r = Rug.evaluate(a.mint)
                print(f"rug: score {r['score']:.0f}")
                if r["dangers"]:
                    print(f"  опасное: {', '.join(r['dangers'])}")
                if r["warns"]:
                    print(f"  замечания: {', '.join(r['warns'])}")
                if not r["ok"]:
                    print("! не прошёл проверку, обойти: --force"); return 1
            if a.paper:
                try:
                    _, q = T.paper_buy(conn, cfg, a.wallet, a.mint, lamports, a.slip)
                except jupiter.JupiterError as e:
                    print(f"Jupiter: {e}"); return 1
                print(f"paper: получено {q['outAmount']} raw, позиция записана")
                return 0
            if a.dry:
                try:
                    _show_dry(T.inspect_buy(conn, cfg, a.wallet, a.mint, lamports, a.slip))
                except (jupiter.JupiterError, RuntimeError) as e:
                    print(f"ошибка: {e}"); return 1
                print("ничего не отправлено")
                return 0
            print(f"покупка {a.sol} SOL -> {a.mint}, slip {a.slip} bps")
            if input("Отправляем? [y/N] ").strip().lower() != "y":
                print("отменено"); return 1
            try:
                sig, _, aw = T.buy(conn, cfg, a.wallet, a.mint, lamports, a.slip)
            except Exception as e:
                print(f"ошибка: {e}"); return 1
            print(f"ok: {sig}")
            print(f"https://solscan.io/tx/{sig}")
        elif a.cmd == "sell":
            row = conn.execute("SELECT * FROM wallets WHERE id = ?", (a.wallet,)).fetchone()
            if row is None:
                print("кошелёк не найден"); return 1
            if a.paper:
                try:
                    out_sol, pnl = T.paper_sell(conn, cfg, a.wallet, a.mint, a.pct, a.slip)
                except (jupiter.JupiterError, RuntimeError) as e:
                    print(f"ошибка: {e}"); return 1
                print(f"paper: закрыто за {out_sol:.9f} SOL, pnl {pnl:+.4f}%")
                return 0
            if a.dry:
                try:
                    info = T.inspect_sell(conn, cfg, a.wallet, a.mint, a.pct, a.slip)
                except (jupiter.JupiterError, RuntimeError) as e:
                    print(f"ошибка: {e}"); return 1
                _show_dry(info)
                print(f"к продаже: {info['amount_raw']} raw")
                print("ничего не отправлено")
                return 0
            print(f"продажа {a.pct}% {a.mint}, slip {a.slip} bps")
            if input("Отправляем? [y/N] ").strip().lower() != "y":
                print("отменено"); return 1
            try:
                sig, _, aw = T.sell(conn, cfg, a.wallet, a.mint, a.pct, a.slip)
            except Exception as e:
                print(f"ошибка: {e}"); return 1
            print(f"ok: {sig}")
            print(f"https://solscan.io/tx/{sig}")
            if aw:
                print(f"автовывод профита: {aw}")
        elif a.cmd == "check":
            rows = Pos.open_rows(conn, a.wallet)
            if not rows:
                print("открытых позиций нет"); return 0
            rpc = solana_client.connect(cfg.rpc_url)
            for r in rows:
                try:
                    p = Pos.pnl_pct(rpc, r)
                except Exception as e:
                    print(f"{r['id']} {r['mint']}: ошибка {e}"); continue
                print(f"{r['id']} {r['mint']} pnl {p:+.4f}%")
                if p <= -a.sl:
                    print("  стоп-лосс")
                    try:
                        _close(conn, cfg, a, r["mint"], "stop")
                    except Exception as e:
                        print(f"  ошибка закрытия: {e}")
                elif a.tp and p >= a.tp:
                    print("  тейк-профит")
                    try:
                        _close(conn, cfg, a, r["mint"], "take")
                    except Exception as e:
                        print(f"  ошибка закрытия: {e}")
        elif a.cmd == "watch":
            rpc = solana_client.connect(cfg.rpc_url)
            print(f"наблюдение: sl -{a.sl}%, tp +{a.tp}%, каждые {a.interval}с. Ctrl+C — стоп")
            try:
                while True:
                    for r in Pos.open_rows(conn, a.wallet):
                        try:
                            p = Pos.pnl_pct(rpc, r)
                        except Exception as e:
                            print(f"[{time.strftime('%H:%M:%S')}] {r['mint'][:8]} ошибка {e}"); continue
                        print(f"[{time.strftime('%H:%M:%S')}] {r['mint'][:8]} {p:+.4f}%")
                        if p <= -a.sl or p >= a.tp:
                            print(f"  {'стоп-лосс' if p <= -a.sl else 'тейк-профит'}")
                            try:
                                _close(conn, cfg, a, r["mint"], "stop" if p <= -a.sl else "take")
                            except Exception as e:
                                print(f"  ошибка: {e}")
                    time.sleep(a.interval)
            except KeyboardInterrupt:
                print("остановлено")
        elif a.cmd == "withdraw":
            lamports = int(round(a.sol * solana_client.LAMPORTS))
            try:
                row, kp, tx, amount = T.build_withdraw(conn, cfg, a.wallet, a.to, lamports)
            except Exception as e:
                print(f"ошибка: {e}"); return 1
            print(f"вывод {amount / solana_client.LAMPORTS:.9f} SOL -> {a.to}")
            if a.dry:
                _show_dry({"payer": str(tx.message.account_keys[0]), "expected": row["address"],
                           "signatures": len(tx.signatures), "instructions": len(tx.message.instructions),
                           "accounts": len(tx.message.account_keys), "size": len(bytes(tx)),
                           "verified": tx.signatures[0].verify(kp.pubkey(), bytes(tx.message)),
                           "out_raw": amount})
                print("ничего не отправлено")
                return 0
            if input("Отправляем? [y/N] ").strip().lower() != "y":
                print("отменено"); return 1
            try:
                sig, _ = T.withdraw(conn, cfg, a.wallet, a.to, lamports)
            except Exception as e:
                print(f"ошибка: {e}"); return 1
            print(f"ok: {sig}")
            print(f"https://solscan.io/tx/{sig}")
        elif a.cmd == "positions":
            rows = Pos.open_rows(conn, a.wallet)
            if not rows:
                print("открытых позиций нет")
            rpc = solana_client.connect(cfg.rpc_url)
            for r in rows:
                try:
                    v = Pos.current_value(rpc, r)
                    base = r["spent_lamports"] / 1e9
                    pnl = (v - base) / base * 100 if base else 0
                    print(f"{r['id']}\t{r['mint']}\t{r['amount_raw']}\t{v:.9f} SOL\t{pnl:+.4f}%")
                except Exception as e:
                    print(f"{r['id']}\t{r['mint']}\t{r['amount_raw']}\t?\t{e}")
        elif a.cmd == "reveal":
            print(W.reveal_mnemonic(conn, cfg, a.wallet))
    return 0

if __name__ == "__main__":
    sys.exit(main())