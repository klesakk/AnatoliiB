import asyncio
import os

import aiohttp

WS = os.environ.get("OMNI_WS", "wss://omni-ws.ston.fi")
QUOTE = "stonfi.omni.v1beta8.QuoteRpc.Quote"
BUILD = "stonfi.omni.v1beta8.TonRpc.BuildSwap"
NATIVE = {"ton": {"native": {}}}


def _asset(addr: str) -> dict:
    return {"ton": {"jetton": addr}}


def _pick(d: dict, keys) -> str:
    for k in keys:
        v = d.get(k)
        if v:
            return str(v)
    return ""


async def _rpc(ws, mid: int, method: str, params: dict):
    await ws.send_json({"jsonrpc": "2.0", "id": mid, "method": method, "params": params})
    while True:
        msg = await ws.receive_json(timeout=8)
        if str(msg.get("id")) != str(mid):
            continue
        if msg.get("error"):
            raise RuntimeError("omniston: " + str(msg["error"])[:120])
        return msg.get("result")


async def build_swap(mint: str, nano: int, wallet: str,
                     slip_pips: int = 1500, timeout: float = 8.0,
                     invert: bool = False) -> list:
    async with aiohttp.ClientSession() as s:
        async with s.ws_connect(WS, heartbeat=20) as ws:
            sub = await _rpc(ws, 1, QUOTE, {
                "input_asset": _asset(mint) if invert else NATIVE,
                "output_asset": NATIVE if invert else _asset(mint),
                "input_units": str(int(nano)),
                "settlement_params": [{"swap": {"max_price_slippage_pips": slip_pips}}],
            })
            loop = asyncio.get_event_loop()
            end = loop.time() + timeout
            quote = None
            bare = None
            while loop.time() < end:
                try:
                    msg = await ws.receive_json(timeout=max(0.5, end - loop.time()))
                except TimeoutError:
                    break
                if msg.get("error"):
                    raise RuntimeError("omniston: " + str(msg["error"])[:120])
                p = msg.get("params") or {}
                if p.get("subscription") is not None and str(p.get("subscription")) != str(sub):
                    continue
                r = p.get("result") or msg.get("result") or {}
                q = (r.get("quote_updated") or r.get("quote") or {})
                if not q:
                    continue
                if q.get("swap"):
                    quote = q
                    break
                bare = q
            if not quote:
                raise RuntimeError("omniston: нет котировки" if not bare
                                   else "omniston: маршрута нет (%s)" % str(bare)[:90])
            try:
                await ws.send_json({"jsonrpc": "2.0", "id": 99,
                                    "method": QUOTE + ".unsubscribe",
                                    "params": [sub]})
            except Exception:
                pass
            qid = _pick(quote, ("quote_id", "id"))
            if not qid:
                raise RuntimeError("omniston: пустой quote_id")
            res = await _rpc(ws, 2, BUILD, {
                "quote_id": qid,
                "transfer_src_address": {"ton": wallet},
                "trader_dst_address": {"ton": wallet},
                "refund_src_address": {"ton": wallet},
                "gas_excess_address": {"ton": wallet},
            })
            out = []
            for m in ((res or {}).get("messages") or []):
                pl = _pick(m, ("payload", "body"))
                to = _pick(m, ("target_address", "address", "target", "destination"))
                val = _pick(m, ("send_amount", "amount", "value", "ton_amount"))
                if not (pl and to):
                    continue
                out.append({"to": to, "value": int(val or 0), "payload": pl})
            if not out:
                raise RuntimeError("omniston: пустая сборка")
            return out
