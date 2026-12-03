import jupiter, solana_client

def sol_per_token(rpc, mint: str) -> float:
    dec = solana_client.token_decimals(rpc, mint)
    q = jupiter.quote(mint, jupiter.WSOL, 10 ** 6)
    out_raw = int(q["outAmount"])
    if out_raw == 0:
        return 0.0
    return (10 ** 6 / solana_client.LAMPORTS) / (out_raw / 10 ** dec)

def buy_preview(rpc, mint: str, lamports: int, slippage_bps: int = 300) -> dict:
    q = jupiter.quote(jupiter.WSOL, mint, lamports, slippage_bps)
    dec = solana_client.token_decimals(rpc, mint)
    out_raw = int(q["outAmount"])
    hops = [s.get("swapInfo", {}).get("label", "?") for s in q.get("routePlan", [])]
    return {
        "in_sol": lamports / solana_client.LAMPORTS,
        "out_tokens": out_raw / 10 ** dec,
        "price_impact_pct": float(q.get("priceImpactPct", 0)) * 100,
        "hops": hops,
        "out_amount_raw": out_raw,
        "min_out_raw": int(q.get("otherAmountThreshold", 0)),
    }

def sell_preview(rpc, mint: str, amount_raw: int, slippage_bps: int = 300) -> dict:
    q = jupiter.quote(mint, jupiter.WSOL, amount_raw, slippage_bps)
    sol_raw = int(q["outAmount"])
    return {
        "out_sol": sol_raw / solana_client.LAMPORTS,
        "min_out_sol": int(q.get("otherAmountThreshold", 0)) / solana_client.LAMPORTS,
        "price_impact_pct": float(q.get("priceImpactPct", 0)) * 100,
        "hops": [s.get("swapInfo", {}).get("label", "?") for s in q.get("routePlan", [])],
    }