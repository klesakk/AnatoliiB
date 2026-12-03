from solders.pubkey import Pubkey
import time
import requests

LAMPORTS = 1_000_000_000
TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
TOKEN_2022_PROGRAM = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"

class Rpc:
    def __init__(self, url: str, timeout: float = 15.0):
        self.url = url
        self.timeout = timeout
        self.s = requests.Session()
        self._id = 0

    def call(self, method: str, params: list, attempts: int = 4):
        last = None
        for i in range(attempts):
            self._id += 1
            try:
                r = self.s.post(
                    self.url,
                    json={"jsonrpc": "2.0", "id": self._id, "method": method, "params": params},
                    timeout=self.timeout,
                )
                if r.status_code == 429 or r.status_code >= 500:
                    raise RuntimeError(f"http {r.status_code}")
                data = r.json()
                if "error" in data:
                    raise RuntimeError(data["error"].get("message", str(data["error"])))
                return data["result"]
            except Exception as e:
                last = e
                time.sleep(0.4 * (2 ** i))
        raise last

def connect(rpc_url: str) -> Rpc:
    return Rpc(rpc_url)

def sol_balance(rpc: Rpc, address: str) -> float:
    res = rpc.call("getBalance", [address, {"commitment": "confirmed"}])
    return res["value"] / LAMPORTS

def token_balances(rpc: Rpc, address: str) -> list:
    out = []
    for program in (TOKEN_PROGRAM, TOKEN_2022_PROGRAM):
        res = rpc.call("getTokenAccountsByOwner",
                       [address, {"programId": program},
                        {"encoding": "jsonParsed", "commitment": "confirmed"}])
        for acc in res["value"]:
            info = acc["account"]["data"]["parsed"]["info"]
            amt = info["tokenAmount"]
            if float(amt["uiAmountString"]) > 0:
                out.append({"mint": info["mint"], "amount": amt["uiAmountString"]})
    return out

def token_raw_balance(rpc: Rpc, owner: str, mint: str) -> int:
    res = rpc.call("getTokenAccountsByOwner",
                   [owner, {"mint": mint},
                    {"encoding": "jsonParsed", "commitment": "confirmed"}])
    total = 0
    for acc in res["value"]:
        info = acc["account"]["data"]["parsed"]["info"]
        total += int(info["tokenAmount"]["amount"])
    return total

def token_decimals(rpc: Rpc, mint: str) -> int:
    res = rpc.call("getTokenSupply", [mint, {"commitment": "confirmed"}])
    return int(res["value"]["decimals"])

def latest_blockhash(rpc: Rpc) -> str:
    return rpc.call("getLatestBlockhash", [{"commitment": "confirmed"}])["value"]["blockhash"]

def simulate(rpc: Rpc, tx_b64: str) -> dict:
    res = rpc.call("simulateTransaction",
                   [tx_b64, {"encoding": "base64", "commitment": "confirmed",
                             "sigVerify": False, "replaceRecentBlockhash": True}])
    return res["value"]

def send_raw(rpc: Rpc, tx_b64: str) -> str:
    return rpc.call("sendTransaction",
                    [tx_b64, {"encoding": "base64", "skipPreflight": True,
                              "maxRetries": 3, "preflightCommitment": "confirmed"}])

def confirm(rpc: Rpc, signature: str, timeout: float = 40.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        res = rpc.call("getSignatureStatuses", [[signature], {"searchTransactionHistory": True}])
        st = res["value"][0]
        if st and st.get("err"):
            raise RuntimeError(f"транзакция упала: {st['err']}")
        if st and st.get("confirmationStatus") in ("confirmed", "finalized"):
            return True
        time.sleep(1.0)
    return False

def token_accounts_raw(conn, address: str) -> list[dict]:
    owner = Pubkey.from_string(address)
    out = []
    for program in (TOKEN_PROGRAM, TOKEN_2022_PROGRAM):
        try:
            resp = conn.get_token_accounts_by_owner_json_parsed(
                owner, TokenAccountOpts(program_id=program))
        except Exception:
            continue
        for acc in resp.value:
            info = acc.account.data.parsed["info"]
            ta = info["tokenAmount"]
            raw = int(ta.get("amount") or 0)
            if raw > 0:
                out.append({"mint": info["mint"], "raw": raw, "decimals": int(ta.get("decimals") or 0)})
    return out
