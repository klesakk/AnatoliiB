import services.pricing as P
import services.ton_trading as TT


def open_rows(conn, wallet_id: int):
    return conn.execute(
        """SELECT p.id, p.mint, p.amount_raw, p.spent_lamports,
                  COALESCE(w.chain, 'sol') AS chain
           FROM positions p JOIN wallets w ON w.id = p.wallet_id
           WHERE p.wallet_id = ? AND p.status = 'open' ORDER BY p.id""",
        (wallet_id,)).fetchall()


def _chain(row) -> str:
    try:
        return row["chain"] or "sol"
    except (IndexError, KeyError):
        return "sol"


def current_value(rpc, row) -> float:
    if _chain(row) == "ton":
        try:
            return TT.quote_sell(row["mint"], int(row["amount_raw"]))["ask_units"] / 1e9
        except Exception:
            return 0.0
    return P.sell_preview(rpc, row["mint"], int(row["amount_raw"]))["out_sol"]


def pnl_pct(rpc, row) -> float:
    base = row["spent_lamports"] / 1e9
    if base == 0:
        return 0.0
    return (current_value(rpc, row) - base) / base * 100
