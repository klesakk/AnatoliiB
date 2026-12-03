import solana_client
import services.ton as ton

def snapshot(conn, address: str) -> dict:
    sol = solana_client.sol_balance(conn, address)
    tokens = solana_client.token_balances(conn, address)
    warnings = []
    if sol == 0:
        warnings.append("на адресе 0 SOL")
    elif sol < 0.01:
        warnings.append("мало SOL на комиссии")
    return {"sol": sol, "tokens": tokens, "warnings": warnings}

def ton_snapshot(address: str) -> dict:
    ton_bal = ton.balance(address)
    tokens = ton.jettons(address)
    warnings = []
    if ton_bal == 0:
        warnings.append("на адресе 0 TON")
    elif ton_bal < 0.05:
        warnings.append("мало TON на комиссии")
    return {"ton": ton_bal, "tokens": tokens, "warnings": warnings}
