import services.pricing as P
import services.ton_trading as TT

TON_DECIMALS = 9


def entry_price(spent_lamports, amount_raw, token_decimals):
    """Цена входа в TON за единицу жетона. None, если данных не хватает."""
    try:
        spent = int(spent_lamports)
        got = int(amount_raw)
        dec = int(token_decimals)
    except (TypeError, ValueError):
        return None
    if spent <= 0 or got <= 0 or dec < 0:
        return None
    tokens = got / (10 ** dec)
    if tokens <= 0:
        return None
    return (spent / (10 ** TON_DECIMALS)) / tokens


def usd_entry(row, usd: float) -> float:
    """Цена входа в USD из колонки entry_price (там TON за жетон)."""
    try:
        ton_px = float(row["entry_price"] or 0)
    except (TypeError, ValueError):
        ton_px = 0.0
    if ton_px <= 0:
        return 0.0
    return ton_px * (usd or 0.0)


def ton_delta(spent: float, worth: float) -> float:
    return (worth or 0.0) - (spent or 0.0)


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
            amt = int(row["amount_raw"])
            if TT.is_curve(row["mint"]):
                return TT.quote_sell_curve(row["mint"], amt)["net"] / 1e9
            return TT.quote_sell(row["mint"], amt)["ask_units"] / 1e9
        except Exception:
            return 0.0
    return P.sell_preview(rpc, row["mint"], int(row["amount_raw"]))["out_sol"]


def pnl_pct(rpc, row):
    base = row["spent_lamports"] / 1e9
    if base == 0:
        return 0.0
    v = current_value(rpc, row)
    if not v:
        return None
    return (v - base) / base * 100
