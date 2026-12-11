import time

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


def merge_open(conn, wallet_id: int, mint: str, add_raw: int, add_spent: int, dec=None):
    """Add a new buy into the latest open position for the same wallet and mint.

    Returns the merged position id, or None when no open position exists.
    """
    r = conn.execute(
        "SELECT id, amount_raw, spent_lamports FROM positions"
        " WHERE wallet_id = ? AND mint = ? AND status = 'open'"
        " ORDER BY id DESC LIMIT 1", (wallet_id, mint)).fetchone()
    if not r:
        return None
    pid = int(r["id"])
    amt = int(r["amount_raw"] or 0) + int(add_raw or 0)
    sp = int(r["spent_lamports"] or 0) + int(add_spent or 0)
    ep = None
    if amt and dec:
        ep = (sp / 1e9) / (amt / 10 ** int(dec))
    conn.execute(
        "UPDATE positions SET amount_raw=?, amount_start=?, spent_lamports=?,"
        " spent_start=?, entry_price=?, token_decimals=? WHERE id=?",
        (str(amt), str(amt), sp, sp, ep, dec, pid))
    return pid

def _chain(row) -> str:
    try:
        return row["chain"] or "sol"
    except (IndexError, KeyError):
        return "sol"


def _get(row, key, default=None):
    try:
        return row[key]
    except (IndexError, KeyError, TypeError):
        return default


def _amt(row) -> int:
    try:
        return int(row["amount_raw"] or 0)
    except (TypeError, ValueError, IndexError, KeyError):
        return 0


def entry_ton(row) -> float:
    """Сумма входа в TON из spent_lamports. 0.0, если данных нет."""
    try:
        return int(row["spent_lamports"] or 0) / 1e9
    except (TypeError, ValueError, IndexError, KeyError):
        return 0.0


def current_value(rpc, row) -> float:
    """Стоимость позиции в TON: кривая, затем Ston, затем Solana."""
    amt = _amt(row)
    mint = _get(row, "mint")
    if amt <= 0 or not mint:
        return 0.0
    try:
        if TT.is_curve(mint):
            return TT.quote_sell_curve(mint, amt)["net"] / 1e9
    except Exception:
        pass
    try:
        if TT._venue(mint) == "dedust":
            _p = TT.dedust_pool(mint)
            if _p:
                return TT._dd_quote(_p, mint, mint, amt) / 1e9
    except Exception:
        pass
    try:
        return TT.quote_sell(mint, amt)["ask_units"] / 1e9
    except Exception:
        pass
    try:
        return P.sell_preview(rpc, mint, amt)["out_sol"]
    except Exception:
        return 0.0


def current_gross(rpc, row) -> float:
    """Стоимость до налога на продажу: PnL не должен считать налог просадкой."""
    amt = _amt(row)
    mint = _get(row, "mint")
    if amt <= 0 or not mint:
        return 0.0
    try:
        if TT.is_curve(mint):
            return TT.quote_sell_curve(mint, amt)["gross"] / 1e9
    except Exception:
        pass
    try:
        if TT._venue(mint) == "dedust":
            _p = TT.dedust_pool(mint)
            if _p:
                return TT._dd_quote(_p, mint, mint, amt) / 1e9
    except Exception:
        pass
    try:
        return TT.quote_sell(mint, amt)["ask_units"] / 1e9
    except Exception:
        pass
    try:
        return P.sell_preview(rpc, mint, amt)["out_sol"]
    except Exception:
        return 0.0


_PC: dict = {}


def current_price_ton(row) -> float:
    """Price in TON per jetton with a short per-mint cache."""
    mint = _get(row, "mint")
    if not mint:
        return 0.0
    hit = _PC.get(mint)
    if hit and time.time() - hit[0] < 15:
        return hit[1]
    v = _price_ton(mint, row)
    if len(_PC) > 800:
        _PC.clear()
    _PC[mint] = (time.time(), v)
    return v


def _price_ton(mint: str, row) -> float:
    try:
        _v = TT._venue(mint)
        if _v == "dex":
            import services.chart as _ch
            tr = _ch._dex_trades(TT._raw(mint))
            if tr:
                return float(tr[-1][1])
        elif _v == "pool":
            return 0.0
    except Exception:
        pass
    try:
        if not TT.is_curve(mint):
            return 0.0
        d = TT.bonding_data(mint)
        x, y = int(d[1]), int(d[3])
        if x <= 0 or y <= 0:
            return 0.0
        dec = int(_get(row, "token_decimals") or 9)
        return (x / y) * (10 ** dec) / 1e9
    except Exception:
        return 0.0


def record_price(conn, mint: str, px: float, every: float = 15.0) -> None:
    if px <= 0 or not mint:
        return
    try:
        last = conn.execute("SELECT ts FROM price_snap WHERE mint = ?"
                            " ORDER BY ts DESC LIMIT 1", (mint,)).fetchone()
        if last and time.time() - float(last[0]) < every:
            return
        conn.execute("INSERT INTO price_snap (mint, ts, px) VALUES (?,?,?)",
                     (mint, time.time(), float(px)))
    except Exception:
        pass


def candles_from_samples(conn, mint: str, tf_min: int, limit: int = 90) -> list:
    """Свечи из собственных замеров цены, когда внешней истории мало."""
    step = max(60, int(tf_min) * 60)
    now = int(time.time())
    start = now - step * limit
    rows = conn.execute("SELECT ts, px FROM price_snap WHERE mint = ? AND ts >= ?"
                        " ORDER BY ts", (mint, start)).fetchall()
    buckets = {}
    for ts, px in rows:
        b = int(ts) // step * step
        cur = buckets.get(b)
        if not cur:
            buckets[b] = [px, px, px, px]
        else:
            cur[1] = max(cur[1], px)
            cur[2] = min(cur[2], px)
            cur[3] = px
    return [{"t": k, "o": v[0], "h": v[1], "l": v[2], "c": v[3]}
            for k, v in sorted(buckets.items())]


def curve_info(mint: str):
    """(налог на продажу в bps, ликвидность в TON) — для торговой панели."""
    try:
        if not TT.is_curve(mint):
            return 0, 0.0
        d = TT.bonding_data(mint)
        return int(d[5]) * 10, int(d[2]) / 1e9
    except Exception:
        return 0, 0.0


def pnl_pct(rpc, row):
    base = entry_ton(row)
    if base == 0:
        return None
    v = current_gross(rpc, row)
    if not v:
        return None
    return (v - base) / base * 100
