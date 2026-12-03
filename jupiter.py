import requests

BASE = "https://lite-api.jup.ag/swap/v1"
WSOL = "So11111111111111111111111111111111111111112"

class JupiterError(RuntimeError):
    pass

def quote(input_mint: str, output_mint: str, amount: int,
          slippage_bps: int = 300, restrict: bool = True, timeout: int = 15) -> dict:
    params = {
        "inputMint": input_mint,
        "outputMint": output_mint,
        "amount": amount,
        "slippageBps": slippage_bps,
    }
    if restrict:
        params["restrictIntermediateTokens"] = "true"
    r = requests.get(f"{BASE}/quote", params=params, timeout=timeout)
    if r.status_code != 200:
        raise JupiterError(f"{r.status_code}: {r.text[:200]}")
    return r.json()

def swap(quote_response: dict, user_pubkey: str, timeout: int = 20) -> str:
    body = {
        "quoteResponse": quote_response,
        "userPublicKey": user_pubkey,
        "wrapAndUnwrapSol": True,
        "dynamicComputeUnitLimit": True,
        "prioritizationFeeLamports": {"priorityLevelWithMaxLamports": {
            "priorityLevel": "high", "maxLamports": 2_000_000}},
    }
    r = requests.post(f"{BASE}/swap", json=body, timeout=timeout)
    if r.status_code != 200:
        raise JupiterError(f"{r.status_code}: {r.text[:300]}")
    return r.json()["swapTransaction"]