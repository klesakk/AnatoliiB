"""Торговля на TON через ston.fi v1 (WalletV4R2, отправка через tonapi)."""
import os
import asyncio, threading
import time
import requests
from pytoniq import Address, begin_cell
from tonsdk.boc import Cell as TsCell
import wallet, vault
import services.ton as ton

STON = os.environ.get("STONFI_API", "https://api.ston.fi").rstrip("/")
TON_ASSET = "EQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAM9c"
def _env(key: str, default: str = "") -> str:
    v = os.environ.get(key)
    if v:
        return v.strip()
    try:
        with open(".env", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith(key + "="):
                    return line.split("=", 1)[1].strip()
    except Exception:
        pass
    return default


FEE_ADDR = _env("TON_FEE_ADDRESS")
FEE_PCT = float(_env("FEE_PCT", "1") or 1)
REFERRAL = FEE_ADDR
FEE_BPS = str(int(round(FEE_PCT * 100))) if FEE_ADDR else "0"
OP_SWAP = 0x6664de2a
OP_TON_TRANSFER = 0x01f3835d
OP_TRANSFER = 0xf8a7ea5
GAS_FWD_T2J = 150_000_000
GAS_J2T = 185_000_000
FWD_J2T = 125_000_000
TON_RESERVE = 10_000_000
NANO = 1_000_000_000
SLIP_BPS = 300


class SwapError(RuntimeError):
    pass


def _phrase(conn, cfg, wallet_id):
    row = conn.execute("SELECT * FROM wallets WHERE id = ?", (wallet_id,)).fetchone()
    if row is None:
        a = conn.execute("SELECT * FROM wallet_archive WHERE id = ?", (wallet_id,)).fetchone()
        if a is not None:
            row = dict(a)
            row.setdefault("version", "")
    if row is None:
        raise LookupError("кошелёк не найден")
    aad = wallet.aad_for(row["client_id"], row["address"], row["derivation_index"], row["key_version"])
    return row, vault.unseal(cfg.master_key, row["salt"], row["nonce"], row["ct"], aad).decode()


_STON_LOCK = threading.Lock()
_STON_LAST = [0.0]
_STON_GAP = 0.12
_Q_C = {}


def _ston_wait():
    with _STON_LOCK:
        now = time.time()
        p = _STON_GAP - (now - _STON_LAST[0])
        if p < 0:
            p = 0.0
        _STON_LAST[0] = now + p
    if p > 0:
        time.sleep(p)


def _sim(offer, ask, units, slip_bps, fee_bps=None, pool=""):
    ck = (offer, ask, int(units), int(slip_bps), fee_bps, pool)
    hit = _Q_C.get(ck)
    if hit and time.time() - hit[0] < 2.5:
        return hit[1]
    params = {
        "offer_address": offer,
        "ask_address": ask,
        "units": str(int(units)),
        "slippage_tolerance": str(round(slip_bps / 10000, 4)),
        "referral_fee_bps": FEE_BPS if fee_bps is None else str(fee_bps),
        "referral_address": REFERRAL,
    }
    if pool:
        params["pool_address"] = pool
    last = None
    for i in range(4):
        _ston_wait()
        try:
            r = requests.post(STON + "/v1/swap/simulate", params=params, timeout=20)
        except Exception as e:
            last = SwapError("simulate сеть: %s" % e)
            time.sleep(min(4.0, 0.5 * (i + 1)))
            continue
        if r.status_code == 200:
            d = r.json()
            if not int(d.get("ask_units") or 0):
                raise SwapError("маршрут не найден")
            if len(_Q_C) > 800:
                _Q_C.clear()
            _Q_C[ck] = (time.time(), d)
            return d
        if r.status_code == 429 or r.status_code >= 500:
            ra = 0.0
            try:
                ra = float(r.headers.get("Retry-After") or 0)
            except Exception:
                ra = 0.0
            last = SwapError("simulate %s: %s" % (r.status_code, r.text[:120]))
            time.sleep(min(6.0, max(ra, 0.6 * (i + 1))))
            continue
        raise SwapError("simulate %s: %s" % (r.status_code, r.text[:160]))
    raise last or SwapError("simulate: нет ответа")

def _min_out(d, slip_bps):
    api_min = int(d.get("min_ask_units") or 0)
    if api_min > 0:
        return api_min
    return int(d["ask_units"]) * (10000 - slip_bps) // 10000


def jetton_wallet(owner, jetton):
    for i in range(3):
        d = ton._get(f"/v2/accounts/{ton.raw(owner)}/jettons/{ton.raw(jetton)}", ttl=0)
        a = (d or {}).get("address") or ((d or {}).get("wallet_address") or {}).get("address")
        if a:
            return Address(a).to_str()
        time.sleep(0.5)
    raise SwapError("jetton-кошелёк не найден")
def _swap_body(user, min_out, ask_wallet, referral=None, deadline=None, ref_fee=0, fwd_gas=0):
    if deadline is None:
        deadline = int(time.time()) + 1200
    inner = (begin_cell().store_coins(int(min_out)).store_address(Address(user))
             .store_coins(int(fwd_gas)).store_maybe_ref(None)
             .store_coins(0).store_maybe_ref(None)
             .store_uint(int(ref_fee), 16))
    inner = inner.store_address(Address(referral)) if referral else inner.store_address(None)
    return (begin_cell().store_uint(OP_SWAP, 32)
            .store_address(Address(ask_wallet))
            .store_address(Address(user))
            .store_address(Address(user))
            .store_uint(int(deadline), 64)
            .store_ref(inner.end_cell())
            .end_cell())


def _swap_body_v1(user, min_out, ask_wallet):
    return (begin_cell().store_uint(0x25938561, 32)
            .store_address(Address(ask_wallet))
            .store_coins(int(min_out))
            .store_address(Address(user))
            .store_address(None)
            .store_uint(0, 1)
            .end_cell())


def _ton_transfer_body(user, amount, payload):
    return (begin_cell().store_uint(OP_TON_TRANSFER, 32).store_uint(0, 64)
            .store_coins(int(amount)).store_address(Address(user))
            .store_maybe_ref(payload).end_cell())
def _transfer(to, amount, response, fwd_amount=0, fwd_payload=None, custom=None):
    return (begin_cell().store_uint(OP_TRANSFER, 32).store_uint(0, 64)
            .store_coins(int(amount)).store_address(Address(to))
            .store_address(Address(response)).store_maybe_ref(custom)
            .store_coins(int(fwd_amount)).store_maybe_ref(fwd_payload).end_cell())
class _V5Shim:
    from pytoniq.contract.wallets.wallet_v5 import WalletV5R1 as _W
    pack_actions = _W.pack_actions


class _MsgWrap:
    def __init__(self, cell):
        self._c = cell

    def serialize(self):
        return self._c



import threading as _thr
import time as _tm
_SLK = {}
_SLG = _thr.Lock()


def _lk(me):
    with _SLG:
        l = _SLK.get(me)
        if l is None:
            l = _SLK[me] = _thr.Lock()
        return l




_INIT_C: dict = {}


def _is_uninit(me: str) -> bool:
    hit = _INIT_C.get(me)
    if hit and time.time() - hit[0] < 90:
        return hit[1]
    try:
        _acc = ton._get("/v2/accounts/%s" % ton.raw(me), ttl=3) or {}
    except Exception:
        _acc = {}
    _st = _acc.get("status")
    if _st:
        uninit = _st in ("uninit", "nonexist", "non-existing")
    else:
        try:
            uninit = ton.seqno(me, fresh=True) == 0
        except Exception:
            uninit = False
    _INIT_C[me] = (time.time(), uninit)
    return uninit

def _applied(me: str, sq: int, uninit: bool) -> bool:
    ok = 0
    for _ in range(2):
        _tm.sleep(0.7)
        try:
            cur = ton.seqno(me, fresh=True)
        except Exception:
            continue
        ok += 1
        if cur > sq or (uninit and cur > 0):
            return True
    return ok == 0

def _transient(e) -> bool:
    m = str(e).lower()
    return ("-701" in m or "cannot apply external" in m or "duplicate" in m
            or "seqno" in m or "timeout" in m or "429" in m or "rate" in m)

def _send_v5(phrase, to_addr, value, payload, tk=False, reserve=TON_RESERVE, have=None,
              bounce=True):
    from pytoniq import Address as PAddress
    from pytoniq_core import begin_cell, Cell as PCell, WalletMessage
    from pytoniq.contract.wallets.wallet_v5 import (
        WalletV5WalletID, WALLET_V5_R1_CODE, WalletV5R1)
    from tonsdk.contract.wallet import mnemonic_to_wallet_key
    if tk:
        me = wallet.ton_tk_v5_address(phrase)
    else:
        me = wallet.ton_v5_address(phrase)
    if have is None:
        have = int(ton.balance(me) * NANO)
    if have < int(value) + reserve - 1_500_000:
        raise SwapError(f"мало TON: {have / NANO:.4f}")
    uninit = _is_uninit(me)
    if tk:
        _, sec = wallet.ton_tk_keypair(phrase)
        _pub = b""
    else:
        _pub, sec = mnemonic_to_wallet_key(wallet.ton_validate(phrase))
    wid = WalletV5WalletID(workchain=0, subwallet_number=0,
                           network_global_id=-239).pack()
    body = PCell.one_from_boc(payload.to_boc(False)) if payload is not None else PCell.empty()
    inner = (begin_cell().store_uint(0, 1).store_uint(1, 1)
             .store_uint(1 if bounce else 0, 1).store_uint(0, 1)
             .store_uint(0, 2).store_address(PAddress(to_addr)).store_coins(int(value))
             .store_uint(0, 1).store_coins(0).store_coins(0).store_uint(0, 64).store_uint(0, 32)
             .store_uint(0, 1).store_uint(1, 1)
             .store_ref(body).end_cell())
    lk = _lk(me)
    err = None
    sq = -1
    with lk:
        for _t in range(3):
            try:
                if uninit:
                    sq = 0
                else:
                    try:
                        sq = ton.seqno(me, fresh=True)
                    except Exception:
                        sq = ton.seqno(me, fresh=False)
                if sq <= 0 and not uninit:
                    for _q in range(4):
                        time.sleep(0.6)
                        try:
                            sq = ton.seqno(me, fresh=True)
                        except Exception:
                            pass
                        if sq > 0:
                            break
                ext = _V5Shim._W.raw_create_transfer_msg(_V5Shim(), sec, sq, wid,
                                                         [WalletMessage(send_mode=3, message=_MsgWrap(inner))])
                ob = (begin_cell().store_uint(2, 2).store_uint(0, 2)
                      .store_address(PAddress(me)).store_coins(0))
                if uninit:
                    if tk:
                        _c, _d, _si = wallet.ton_tk_cells(phrase)
                    else:
                        _d = WalletV5R1.create_data_cell(public_key=_pub, wc=0, wallet_id=wid)
                        _si = (begin_cell().store_uint(0, 2).store_uint(1, 1).store_ref(WALLET_V5_R1_CODE)
                               .store_uint(1, 1).store_ref(_d).store_uint(0, 1).end_cell())
                    ob.store_uint(1, 1).store_uint(1, 1).store_ref(_si)
                else:
                    ob.store_uint(0, 1)
                ob.store_uint(1, 1)
                outer = ob.store_ref(ext).end_cell()
                return {"wallet": me, "seqno": sq,
                        "hash": ton.send_boc(outer.to_boc(False))}
            except Exception as e:
                err = e
                if not _transient(e):
                    raise
                uninit = False
                _tm.sleep(1.5)
        if sq < 0 or _applied(me, max(sq, 0), False):
            return {"wallet": me, "seqno": max(sq, 0), "hash": ""}
        raise err


def _pick(phrase, index, version, addr_hint="", have_hint=0):
    if addr_hint and version:
        try:
            a = wallet.ton_address(phrase, index, version)
        except Exception:
            a = ""
        if a and ton.addr_friendly(a) == ton.addr_friendly(addr_hint):
            return version, a, int(have_hint or 0) or int(ton.balance(a) * NANO)
    order = []
    for v in (version, "v5tk", "v5", "v4r2"):
        if v and v not in order:
            order.append(v)
    first = ("", "", 0)
    err = None
    for v in order:
        try:
            a = wallet.ton_address(phrase, index, v)
            b = int(ton.balance(a) * NANO)
        except Exception as e:
            err = e
            continue
        if b > 0:
            return v, a, b
        if not first[1]:
            first = (v, a, b)
    if not first[1]:
        raise SwapError(str(err or "нет связи с TON"))
    return first


def _send(phrase, index, to_addr, value, payload, version="v4r2", reserve=TON_RESERVE,
          me="", have=0, bounce=True):
    version, me, have = _pick(phrase, index, version, me, have)
    if have < int(value) + reserve - 1_500_000:
        raise SwapError(f"мало TON: {have / NANO:.4f}")
    if version in ("v5tk", "v5"):
        return _send_v5(phrase, to_addr, value, payload, tk=(version == "v5tk"),
                        reserve=reserve, have=have, bounce=bounce)
    w = wallet.ton_wallet(phrase, index)
    cell = TsCell.one_from_boc(payload.to_boc(False)) if payload is not None else None
    lk = _lk(me)
    err = None
    sq = -1
    with lk:
        for _t in range(3):
            try:
                try:
                    sq = ton.seqno(me, fresh=True)
                except Exception:
                    sq = ton.seqno(me, fresh=False)
                for _q in range(4):
                    if sq > 0 or have <= 0:
                        break
                    time.sleep(0.6)
                    try:
                        sq = ton.seqno(me, fresh=True)
                    except Exception:
                        pass
                msg = w.create_transfer_message(to_addr=to_addr, amount=int(value), seqno=sq,
                                         payload=cell, bounce=bounce)
                return {"wallet": me, "seqno": sq,
                        "hash": ton.send_boc(msg["message"].to_boc(False))}
            except Exception as e:
                err = e
                if not _transient(e):
                    raise
                _tm.sleep(1.5)
        if sq < 0 or _applied(me, max(sq, 0), False):
            return {"wallet": me, "seqno": max(sq, 0), "hash": ""}
        raise err


def _gas(gp, fwd_default, floor=80_000_000):
    fwd = int(gp.get("forward_gas") or fwd_default)
    est = int(gp.get("estimated_gas_consumption") or 0)
    return max(floor, min(max(est * 2, 150_000_000), 200_000_000))


_POOL_C = {}


def _pools(mint: str) -> list:
    hit = _POOL_C.get(mint)
    if hit and time.time() - hit[0] < 90:
        return hit[1]
    out = []
    for i in range(3):
        try:
            r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % mint, timeout=10)
            if r.status_code == 429:
                time.sleep(0.7 * (i + 1))
                continue
            pairs = (r.json() or {}).get("pairs") or []
            st = [x for x in pairs if (x.get("dexId") or "") == "stonfi" and x.get("pairAddress")]
            st.sort(key=lambda x: float((x.get("liquidity") or {}).get("usd") or 0), reverse=True)
            out = [x["pairAddress"] for x in st]
            break
        except Exception:
            time.sleep(0.5 * (i + 1))
    if not out and hit:
        return hit[1]
    _POOL_C[mint] = (time.time(), out)
    return out

def _sim_best(offer, ask, units, slip_bps, fee_bps=None, mint="", limit=4):
    pools = _pools(mint)[:limit]
    best = None
    for pool in pools:
        try:
            d = _sim(offer, ask, units, slip_bps, fee_bps, pool)
        except Exception:
            continue
        v2 = int((d.get("router") or {}).get("major_version") or 2) == 2
        key = (int(d.get("ask_units") or 0), 1 if v2 else 0)
        if best is None or key > best[0]:
            best = (key, d)
    if best:
        return best[1]
    try:
        return _sim(offer, ask, units, slip_bps, fee_bps, pools[0] if pools else "")
    except SwapError as e:
        t = str(e)
        if "locked" in t or "1999" in t or "1051" in t:
            raise SwapError("токен торгуется на внешнем DEX, маршрута ston.fi нет")
        raise

def _slip(nano):
    t = int(nano) / NANO
    if t <= 0.05:
        return 300
    if t <= 0.2:
        return 400
    if t <= 1:
        return 600
    if t <= 5:
        return 800
    return 1000


def quote_buy(mint, nano, slip_bps=SLIP_BPS, quick=False):
    _u = int(slip_bps or 0)
    slip = _slip(nano) if _u <= 0 else min(_u, 2000)
    d = _sim_best(TON_ASSET, mint, nano, slip, 0, mint, 1 if quick else 8)
    gp = d.get("gas_params") or {}
    gas = _gas(gp, GAS_FWD_T2J)
    fwd_v = int(gp.get("estimated_gas_consumption") or 0)
    return {"ask_units": int(d["ask_units"]), "min_out": _min_out(d, slip), "slip": slip,
            "router": d["router_address"], "pay_to": d["offer_jetton_wallet"],
            "ask_wallet": d["ask_jetton_wallet"], "gas": gas,
            "fwd": fwd_v, "ver": int((d.get("router") or {}).get("major_version") or 2),
            "pton_master": (d.get("router") or {}).get("pton_master_address") or "",
            "value": int(nano) + 220_000_000}


def _bal_retry(addr, mint, tries=3):
    for i in range(tries):
        try:
            return token_balance(addr, mint)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(0.7)


def _raw(addr: str) -> str:
    """Raw workchain:hex form of an EQ/UQ address."""
    try:
        import base64
        a0 = (addr or "").strip()
        if ":" in a0:
            return a0.lower()
        b = base64.urlsafe_b64decode(a0 + "=" * (-len(a0) % 4))
        if len(b) < 34:
            return ""
        return "%d:%s" % (b[1], b[2:34].hex())
    except Exception:
        return ""


_CURVE_MEM: dict = {}
DEX_BUY = 0xaf750d34
DEX_MAGIC = 0xf7ecea4c
DEX_REF = "EQDCcFymkr7vpSKJXMBSLDyojJXTIpjkJ1g-ZjGcIRCQ6gHc"
DEX_GAS = 50_000_000


def _ops_of(mint: str) -> frozenset:
    """Curve ops seen on the jetton master; empty when unknown or not a curve."""
    hit = _CURVE_MEM.get(mint)
    if hit is not None:
        return hit
    ops = set()
    r = _raw(mint)
    ok = False
    if r:
        for _a in range(3):
            try:
                resp = requests.get("https://toncenter.com/api/v3/transactions",
                                    params={"account": r, "limit": 25, "include_msg_body": "true"},
                                    timeout=8)
            except Exception:
                time.sleep(1.0)
                continue
            if resp.status_code == 429:
                time.sleep(0.4 * (_a + 1))
                continue
            if resp.status_code != 200:
                break
            ok = True
            for t in (resp.json() or {}).get("transactions") or []:
                b = ((t.get("in_msg") or {}).get("message_content") or {}).get("body") or ""
                if not b:
                    continue
                try:
                    import base64
                    from pytoniq_core import Cell
                    c = Cell.one_from_boc(base64.b64decode(b + "=" * (-len(b) % 4)))
                except Exception:
                    continue
                s0 = c.begin_parse()
                if s0.remaining_bits >= 32:
                    op = s0.load_uint(32)
                    if op in (DEX_BUY, DEX_SELL, CURVE_BUY, CURVE_SELL):
                        ops.add(op)
                if len(ops) >= 2:
                    break
            break
    res = frozenset(ops)
    if ok or not r:
        if len(_CURVE_MEM) > 2000:
            _CURVE_MEM.clear()
        _CURVE_MEM[mint] = res
    return res

def _is_curve(mint: str, kind: str = "") -> bool:
    ops = _ops_of(mint)
    if not ops:
        return False
    if kind == "dex":
        return bool(ops & {DEX_BUY, DEX_SELL})
    if kind == "pre":
        return bool(ops & {CURVE_BUY, CURVE_SELL})
    return True

def buy_dex(conn, cfg, wallet_id, mint, nano, slip_bps=300, quick=False):
    """Buy on the master-curve DEX (op 0xaf750d34, gas baked into value)."""
    from pytoniq_core import begin_cell, Address
    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    to = _raw(mint)
    import services.chart as _ch
    tr = _ch._dex_trades(to)
    if not tr:
        raise SwapError("нет сделок по кривой")
    price = float(tr[-1][1]) or 0.0
    if price <= 0:
        raise SwapError("нет цены")
    out = int(int(nano) / price)
    slip = max(2500 if int(nano) < 50_000_000 else 300, int(slip_bps or 300))
    out = max(1, out * (10000 - slip) // 10000)
    value = int(nano) + DEX_GAS
    have = int(ton.balance(row["address"]) * NANO)
    if have < value + 5_000_000:
        raise SwapError("мало TON: %.4f, нужно %.4f" % (have / NANO, (value + 5_000_000) / NANO))
    try:
        base = token_balance(row["address"], mint)
    except Exception:
        base = 0
    qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
    body = (begin_cell().store_uint(DEX_BUY, 32).store_uint(qid, 64)
            .store_coins(out).store_uint(0, 1)
            .store_ref(begin_cell().store_uint(DEX_MAGIC, 32)
                       .store_address(Address(DEX_REF)).end_cell()).end_cell())
    r = _send(phrase, row["derivation_index"], to, value, body,
              row["version"] or "", reserve=1_000_000, me=row["address"], have=have)
    h = r.get("hash") or ""
    got = 0
    for _j in range(10):
        time.sleep(0.4 if _j < 5 else 1.0)
        try:
            got = token_balance(row["address"], mint) - base
        except Exception:
            got = 0
        if got > 0:
            break
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}


DEX_SELL = 0x68e870fe
DEX_SELL_GAS = 60_000_000


def sell_dex(conn, cfg, wallet_id, mint, amount_raw, slip_bps=300):
    """Sell on the master-curve DEX (op 0x68e870fe, owner refund in body)."""
    from pytoniq_core import begin_cell, Address
    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    amt = int(amount_raw)
    if amt <= 0:
        raise SwapError("нулевой объём")
    to = _raw(mint)
    import services.chart as _ch
    tr = _ch._dex_trades(to)
    if not tr:
        raise SwapError("нет сделок по кривой")
    price = float(tr[-1][1]) or 0.0
    if price <= 0:
        raise SwapError("нет цены")
    gross = int(amt * price)
    slip = max(100, int(slip_bps or 300))
    min_out = max(1, gross * (10000 - slip) // 10000)
    qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
    body = (begin_cell().store_uint(DEX_SELL, 32).store_uint(qid, 64)
            .store_coins(amt).store_coins(min_out)
            .store_address(Address(row["address"])).store_uint(1, 1)
            .store_ref(begin_cell().store_uint(DEX_MAGIC, 32)
                       .store_address(Address(DEX_REF)).end_cell()).end_cell())
    try:
        have = int(ton.balance(row["address"]) * NANO)
    except Exception:
        have = 0
    before = have
    r = _send(phrase, row["derivation_index"], to, DEX_SELL_GAS, body,
              row["version"] or "", reserve=1_000_000, me=row["address"], have=have)
    h = r.get("hash") or ""
    got = 0
    for _j in range(10):
        time.sleep(0.5 if _j < 5 else 1.2)
        try:
            got = int(ton.balance(row["address"]) * NANO) - before
        except Exception:
            got = 0
        if got > 0:
            break
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}


_VENUE: dict = {}


DEDUST_FACTORY = "EQBfBWT7X2BHg9tXAxzhz2aKiNTU1tpt5NsiK0uSDW_YAJ67"
DEDUST_VAULT_TON = "0:A62E788FB042F86DF044EB1205E0FC7695C227A164B65895B834F1EB29DE570B"
DEDUST_ROUTER = "0:DAE153A74D894BBC32748198CD626E4F5DF4A69AD2FA56CE80FC2644B5708D20"
OP_VAULT_NATIVE = 0xEA06185D
OP_VAULT_JETTON = 0xe3a0d482
DD_GAS = 90_000_000
DD_BUY_GAS = 75_000_000
DD_SELL_PAD = 38_000_000
_DD_POOL: dict = {}
_DD_VAULT: dict = {}


def run_get_args(addr: str, method: str, args: list, tries: int = 2):
    """run_get with get-method arguments (liteserver, tonapi cannot do it)."""
    from pytoniq_core import Address as PAddr
    last = None
    for _i in range(tries):
        loop, cli = _lite()
        try:
            r = asyncio.run_coroutine_threadsafe(
                cli.run_get_method(PAddr(addr), method, args), loop).result(20)
            if isinstance(r, tuple):
                r = r[-1] if not isinstance(r[0], int) else r[1]
            return list(r or [])
        except Exception as e:
            last = e
            _lite_reset()
    raise SwapError("liteserver: %s" % last)


def _dd_asset(mint: str):
    """Asset slice for get-methods: 0 native / 1 jetton + workchain + hash."""
    from pytoniq_core import begin_cell, Address
    if not mint:
        return begin_cell().store_uint(0, 4).end_cell()
    a = Address(mint)
    return (begin_cell().store_uint(1, 2).store_int(a.wc, 8)
            .store_bytes(getattr(a, "hash_part", None) or a.hash).end_cell())


def _dd_addr(stack) -> str:
    for it in stack or []:
        try:
            return ton.addr_friendly(str(_dd_obj(it)))
        except Exception:
            continue
    return ""


def _dd_live(pool: str) -> bool:
    try:
        r = _nums(run_get_args(pool, "get_reserves", []))
    except Exception:
        return False
    return len(r) >= 2 and r[0] > 0 and r[1] > 0


def dedust_pool(mint: str) -> str:
    """Pool for TON/mint: dexscreener first, factory as reserve, reserves must be live."""
    hit = _DD_POOL.get(mint)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    out = ""
    for _i in range(3):
        try:
            r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % mint,
                             timeout=10)
            if r.status_code == 429:
                time.sleep(0.7 * (_i + 1))
                continue
            for x in (r.json() or {}).get("pairs") or []:
                if (x.get("dexId") or "") != "dedust" or not x.get("pairAddress"):
                    continue
                out = x["pairAddress"]
                break
            break
        except Exception:
            time.sleep(0.5 * (_i + 1))
    if not out:
        try:
            out = _dd_addr(run_get_args(DEDUST_FACTORY, "get_pool_address",
                                        [0, _dd_asset(""), _dd_asset(mint)]))
        except Exception:
            out = ""
    if out and not _dd_live(out):
        out = ""
    if len(_DD_POOL) > 500:
        _DD_POOL.clear()
    _DD_POOL[mint] = (time.time(), out)
    return out


def _dd_jetton_vault(mint: str) -> str:
    hit = _DD_VAULT.get(mint)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    out = ""
    try:
        out = _dd_addr(run_get_args(DEDUST_FACTORY, "get_vault_address", [_dd_asset(mint)]))
    except Exception:
        out = ""
    for _a in range(2):
        if out:
            break
        pool = dedust_pool(mint)
        if not pool:
            time.sleep(0.4)
            continue
        try:
            r = requests.get("https://toncenter.com/api/v3/transactions",
                             params={"account": pool, "limit": 60}, timeout=20)
            cnt = {}
            for t in (r.json() or {}).get("transactions") or []:
                src = ((t.get("in_msg") or {}).get("source") or "").upper()
                if not src or src == DEDUST_ROUTER.upper():
                    continue
                cnt[src] = cnt.get(src, 0) + 1
            if cnt:
                best = sorted(cnt.items(), key=lambda x: -x[1])[0][0]
                out = ton.addr_friendly(best)
        except Exception:
            out = ""
        time.sleep(0.4)
    if len(_DD_VAULT) > 300:
        _DD_VAULT.clear()
    _DD_VAULT[mint] = (time.time() if out else time.time() - 840, out)
    return out


def _dd_obj(it):
    """Stack item as a parseable object: .value is sometimes the string '<none>'."""
    v = getattr(it, "value", it)
    if isinstance(v, (int, str)) or v is None:
        return it
    return v


def _dd_side(it) -> int:
    v = _dd_obj(it)
    try:
        return v.load_uint(4) if hasattr(v, "load_uint") else v.begin_parse().load_uint(4)
    except Exception:
        return -1


def _dd_reserves(pool: str):
    """(ton, jetton) reserves; the TON side is detected, not assumed."""
    st = run_get_args(pool, "get_assets", [])
    sides = [_dd_side(it) for it in st]
    r = _nums(run_get_args(pool, "get_reserves", []))
    if len(r) < 2 or sorted(sides) != [0, 1]:
        raise SwapError("dedust: резервы не читаются (%s / %s)" % (sides, len(r)))
    return (r[0], r[1]) if sides[0] == 0 else (r[1], r[0])


_DD_DEC: dict = {}


def _dd_dec(mint: str) -> int:
    """Jetton decimals, 9 when unknown."""
    if not mint:
        return 9
    hit = _DD_DEC.get(mint)
    if hit and time.time() - hit[0] < 3600:
        return hit[1]
    d = 9
    try:
        d = int(token_meta(mint).get("decimals") or 9)
    except Exception:
        d = 9
    if not 0 <= d <= 18:
        d = 9
    _DD_DEC[mint] = (time.time(), d)
    return d


def _dd_fee(pool: str) -> int:
    """Trade fee in basis points from the pool, 25 by default."""
    try:
        f = _nums(run_get_args(pool, "get_trade_fee", []))
        if len(f) >= 2 and int(f[1]) > 0:
            return max(0, min(999, int(f[0]) * 10000 // int(f[1])))
    except Exception:
        pass
    return 25


def _dd_quote(pool: str, mint: str, in_mint: str, amount: int) -> int:
    """Output in raw pool units from reserves; V2 has no estimate getter."""
    rt, rj = _dd_reserves(pool)
    if rt <= 0 or rj <= 0:
        raise SwapError("dedust: пустые резервы")
    keep = 10000 - _dd_fee(pool)
    r_t = rt
    r_j = rj
    amt = int(amount)
    if in_mint:
        return int(r_t * amt * keep // (r_j * 10000 + amt * keep))
    return int(r_j * amt * keep // (r_t * 10000 + amt * keep))


def _dd_op(im) -> int:
    v = (im or {}).get("op_code")
    if v is None:
        return -1
    try:
        return int(v, 16) if isinstance(v, str) else int(v)
    except Exception:
        return -1


def _dd_in(addr: str, t0: int) -> int:
    """Incoming TON after t0, excluding excess refunds and bounces."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("utime") or 0) < t0:
            continue
        im = t.get("in_msg") or {}
        if not (im.get("source") or {}).get("address"):
            continue
        if _dd_op(im) in (0xD53276DB, 0xFFFFFFFF, -1):
            continue
        total += int(im.get("value") or 0)
    return total


def _dd_excess(addr: str, t0: int) -> int:
    """Excess refunds after t0 (they are not sale income)."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("utime") or 0) < t0:
            continue
        im = t.get("in_msg") or {}
        if _dd_op(im) == 0xD53276DB:
            total += int(im.get("value") or 0)
    return total


def _dd_out(addr: str, t0: int) -> int:
    """TON the wallet sent out after t0 (swap value and gas)."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("utime") or 0) < t0:
            continue
        for o in (t.get("out_msgs") or []):
            total += int(o.get("value") or 0)
    return total


def _dd_paid(addr: str, t0: int) -> int:
    """TON actually paid out by a swap after t0 (payout ops only)."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("utime") or 0) < t0:
            continue
        im = t.get("in_msg") or {}
        if _dd_op(im) in (0xD53276DB, 0xFFFFFFFF, -1):
            continue
        total += int(im.get("value") or 0)
    return total


def _dd_payout(addr: str, t0: int) -> int:
    """Payout TON of a sell (op 0x474F86CF) after t0. Gas refunds are not income."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("utime") or 0) < t0:
            continue
        im = t.get("in_msg") or {}
        if _dd_op(im) != 0x474F86CF:
            continue
        total += int(im.get("value") or 0)
    return total


def _dd_params(who):
    # deadline, fulfill, reject: оба адреса обязательны, иначе остаток газа
    # уходит в addr_none и сгорает вместо возврата excess-сообщением
    from pytoniq_core import begin_cell, Address
    me = Address(who)
    return (begin_cell().store_uint(int(time.time()) + 600, 32)
            .store_address(me).store_address(me)
            .store_maybe_ref(None).store_maybe_ref(None).end_cell())


def buy_dedust(conn, cfg, wallet_id, mint, nano, slip_bps=300, quick=False):
    """Buy on DeDust through the router (op 0xea06185d)."""
    from pytoniq_core import begin_cell, Address
    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    pool = dedust_pool(mint)
    if not pool:
        raise SwapError("нет пула dedust")
    nano = int(nano)
    slip = max(2500 if nano < 50_000_000 else 500, int(slip_bps or 300))
    out = _dd_quote(pool, mint, "", nano)
    limit = max(1, out * (10000 - slip) // 10000)
    value = nano + DD_BUY_GAS
    have = int(ton.balance(row["address"]) * NANO)
    if have < value + 5_000_000:
        raise SwapError("мало TON: %.4f, нужно %.4f"
                        % (have / NANO, (value + 5_000_000) / NANO))
    try:
        base = token_balance(row["address"], mint)
    except Exception:
        base = 0
    qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
    body = (begin_cell().store_uint(OP_VAULT_NATIVE, 32).store_uint(qid, 64)
            .store_coins(nano).store_address(Address(pool)).store_uint(0, 1)
            .store_coins(limit).store_maybe_ref(None)
            .store_ref(_dd_params(row["address"])).end_cell())
    r = _send(phrase, row["derivation_index"], ton.addr_friendly(DEDUST_ROUTER),
              value, body, row["version"] or "", reserve=1_000_000,
              me=row["address"], have=have)
    h = r.get("hash") or ""
    if quick:
        return {"hash": h, "wallet": row["address"], "filled": 0, "out_raw": out}
    got = 0
    for _j in range(10):
        time.sleep(0.4 if _j < 5 else 1.0)
        try:
            got = token_balance(row["address"], mint) - base
        except Exception:
            got = 0
        if got > 0:
            break
    if got <= 0:
        st = _msg_ok(h) if h else None
        raise SwapError("жетоны не пришли, TON вернулся рефандом"
                        if st == "fail" else "жетоны не пришли")
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}


def sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps=300):
    """Sell on DeDust: jetton transfer to the jetton vault with swap payload."""
    from pytoniq_core import begin_cell, Address
    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    amt = int(amount_raw)
    if amt <= 0:
        raise SwapError("нулевой объём")
    pool = dedust_pool(mint)
    if not pool:
        raise SwapError("нет пула dedust")
    jv = _dd_jetton_vault(mint)
    if not jv:
        raise SwapError("нет вольта для жетона")
    have_tk = token_balance(row["address"], mint)
    if have_tk <= 0:
        raise SwapError("на кошельке нет этого токена")
    amt = min(amt, have_tk)
    slip = max(200, int(slip_bps or 300))
    out = _dd_quote(pool, mint, mint, amt)
    min_out = max(1, out * (10000 - slip) // 10000)
    payload = (begin_cell().store_uint(OP_VAULT_JETTON, 32)
               .store_address(Address(pool)).store_uint(0, 1)
               .store_coins(min_out).store_maybe_ref(None)
               .store_ref(_dd_params(row["address"])).end_cell())
    jw = jetton_wallet(row["address"], mint)
    body = _transfer(jv, amt, row["address"], DD_GAS, payload)
    try:
        have = int(ton.balance(row["address"]) * NANO)
    except Exception:
        have = 0
    before = have - (DD_GAS + DD_SELL_PAD)
    r = _send(phrase, row["derivation_index"], jw, DD_GAS + DD_SELL_PAD, body,
              row["version"] or "", reserve=1_000_000,
              me=row["address"], have=have)
    h = r.get("hash") or ""
    filled = 0
    cur = before
    t0 = int(time.time()) - 1
    # окно до ~30 с: выплата приходит позже прежних 15 с
    for _j in range(40):
        time.sleep(0.5 if _j < 20 else 1.0)
        _p = _dd_payout(row["address"], t0)
        if _p > 0:
            filled = _p
            break
        try:
            cur = int(ton.balance(row["address"]) * NANO)
        except Exception:
            pass
    if filled == 0:
        # опкод выплаты не увидели — берём любой нерефандный приход
        filled = _dd_in(row["address"], t0)
    if filled == 0:
        # сообщений нет вовсе: если жетон ушёл с кошелька, сделка состоялась
        left = -1
        try:
            left = token_balance(row["address"], mint)
        except Exception:
            left = -1
        if 0 <= left < have_tk:
            filled = max(1, cur - before)
    if filled == 0:
        raise SwapError("TON не пришёл от продажи")
    return {"hash": h, "wallet": row["address"], "filled": filled,
            "out_raw": filled}


def _dd_pair(mint: str) -> str:
    """Any dedust pair for the mint, even if reserves are unreadable."""
    try:
        r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % mint,
                         timeout=10)
        for x in (r.json() or {}).get("pairs") or []:
            if (x.get("dexId") or "") == "dedust" and x.get("pairAddress"):
                return x["pairAddress"]
    except Exception:
        pass
    return ""


def _venue(mint: str) -> str:
    """Where the token trades: pool, presale curve or external dex."""
    hit = _VENUE.get(mint)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    v = ""
    _p = ""
    try:
        _p = _dd_pair(mint)
    except Exception:
        _p = ""
    if _p:
        try:
            v = "dedust" if _dd_reserves(_p) else "omni"
        except Exception:
            v = "omni"
    if not v:
        ops = _ops_of(mint)
        if ops & {DEX_BUY, DEX_SELL}:
            v = "dex"
        elif ops:
            v = "presale"
    if len(_VENUE) > 500:
        _VENUE.clear()
    _VENUE[mint] = (time.time(), v)
    return v


def buy(conn, cfg, wallet_id, mint, nano, slip_bps=SLIP_BPS, quick=False, have_hint=0):
    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    try:
        if _is_curve(mint, "dex"):
            return buy_dex(conn, cfg, wallet_id, mint, nano, slip_bps, quick)
    except SwapError:
        raise
    except Exception:
        pass
    if _venue(mint) == "dedust":
        try:
            return buy_dedust(conn, cfg, wallet_id, mint, nano, slip_bps, quick)
        except SwapError as _dd:
            if "нет пула" not in str(_dd):
                raise
    try:
        q = quote_buy(mint, nano, slip_bps, quick)
    except SwapError as _e:
        _t = str(_e)
        if "внешнем DEX" in _t or "занят" in _t or "нет маршрута" in _t:
            _b0 = 0
            try:
                _b0 = token_balance(row["address"], mint)
            except Exception:
                _b0 = 0
            try:
                _r = buy_omni(conn, cfg, wallet_id, mint, nano, slip_bps)
            except Exception:
                raise SwapError("нет маршрута: ston.fi и агрегатор не дали цену")
            _h = _r.get("hash") or ""
            _got = 0
            for _ in range(10):
                time.sleep(0.6)
                try:
                    _got = token_balance(row["address"], mint) - _b0
                except Exception:
                    _got = 0
                if _got > 0:
                    break
            return {"hash": _h, "wallet": row["address"],
                    "filled": _got, "out_raw": _got, "omni": True}
        raise
    need = int(q["value"])
    have = int(have_hint) or int(ton.balance(row["address"]) * NANO)
    if have < need + 1_000_000:
        v = have - 1_000_000
        if v < int(nano) + 200_000_000:
            raise SwapError("мало TON: %.4f, нужно %.4f" % (have / NANO, (need + 1_000_000) / NANO))
        q["value"] = v
    q["gas"] = max(int(q["gas"]), 70_000_000)
    base = 0
    if os.environ.get("TT_DEBUG"):
        base = _bal_retry(row["address"], mint, 1 if quick else 3)
        print("dbg base=%d value=%d ver=%s" % (base, int(q["value"]), q.get("ver")), flush=True)
    pm = q.get("pton_master") or ""
    my_pton = ""
    if int(q.get("ver") or 2) == 1 and pm:
        try:
            my_pton = jetton_wallet(row["address"], pm)
        except Exception:
            my_pton = ""
    if my_pton:
        _send(phrase, row["derivation_index"], my_pton, int(nano) + 60_000_000,
              _ton_transfer_body(row["address"], nano, None), row["version"] or "",
              reserve=1_000_000, me=my_pton)
        got = 0
        for _ in range(2 if quick else 10):
            time.sleep(0.8 if quick else 2)
            try:
                got = token_balance(row["address"], pm)
            except Exception:
                got = 0
            if got >= int(nano):
                break
        if got <= 0:
            if quick:
                got = int(nano)
            else:
                raise SwapError("pTON не смонтировался")
        amt = min(got, int(nano))
        body = _swap_body_v1(row["address"], q["min_out"], q["ask_wallet"])
        payload = _transfer(q["pay_to"], amt, row["address"], int(q.get("fwd") or 0), body)
        res = _send(phrase, row["derivation_index"], my_pton, q["value"] + 30_000_000,
                    payload, row["version"] or "", reserve=1_000_000)
    else:
        body = _swap_body(row["address"], q["min_out"], q["ask_wallet"], fwd_gas=0)
        payload = _ton_transfer_body(row["address"], nano, body)
        res = _send(phrase, row["derivation_index"], q["pay_to"], q["value"], payload,
                    row["version"] or "", reserve=1_000_000, me=row["address"], have=have)
    sq_used = int(res.get("seqno") or 0)
    if quick:
        res.update(mint=mint, out_raw=q["ask_units"], filled=0, min_out=q["min_out"])
        return res
    got = 0
    fails = 0
    applied = False
    failed = ""

    def _tx_of(h):
        for _ in range(3):
            try:
                d = ton._get("/v2/blockchain/messages/%s/transaction" % h, None, 2, 0)
                if d:
                    return d
            except Exception:
                pass
            time.sleep(0.7)
        return None

    def _check(h, sq):
        nonlocal applied, failed
        if h:
            tx = _tx_of(h)
            if tx:
                cp = (tx.get("compute_phase") or {}).get("exit_code")
                ap = (tx.get("action_phase") or {}).get("result_code")
                ab = bool((tx.get("description") or {}).get("aborted"))
                if ab or (cp not in (None, 0)) or (ap not in (None, 0)):
                    failed = "exit %s / result %s" % (cp, ap)
                else:
                    applied = True
                return
        if sq:
            for _i in range(8):
                try:
                    if ton.seqno(row["address"], fresh=True) > sq:
                        applied = True
                        return
                except Exception:
                    pass
                time.sleep(1.0)

    def _wait_tokens(rounds, first=0.4, delay=1.0):
        nonlocal got, fails
        for _i in range(rounds):
            time.sleep(first if _i < 6 else delay)
            try:
                got = token_balance(row["address"], mint) - base
                fails = 0
            except Exception:
                fails += 1
            if got <= 0:
                try:
                    _m = ton.addr_friendly(mint)
                    for _j in ton.jettons(row["address"]):
                        if ton.addr_friendly(_j["mint"]) == _m:
                            _alt = int(_j["amount"]) - base
                            if _alt > got:
                                got = _alt
                            break
                except Exception:
                    pass
            if os.environ.get("TT_DEBUG"):
                print("dbg poll %d got=%d applied=%s failed=%s" % (_i, got, applied, failed), flush=True)
            if got > 0:
                return True
        return False

    if not _wait_tokens(8):
        _check(res.get("hash") or "", sq_used)
        if not applied and not failed:
            try:
                q2 = quote_buy(mint, nano, min(2000, max(300, int(slip_bps or 500) * 2)))
            except Exception:
                q2 = None
            if q2:
                try:
                    body2 = _swap_body(row["address"], q2["min_out"], q2["ask_wallet"], fwd_gas=0)
                    payload2 = _ton_transfer_body(row["address"], nano, body2)
                    r2 = _send(phrase, row["derivation_index"], q2["pay_to"], int(q2["value"]),
                               payload2, row["version"] or "", reserve=1_000_000,
                               me=row["address"], have=have)
                    _check(r2.get("hash") or "", int(r2.get("seqno") or 0))
                    if applied and _wait_tokens(8):
                        q = q2
                except Exception:
                    pass
    if applied and got <= 0:
        _wait_tokens(10, 1.5, 1.5)
        if got <= 0:
            got = int(q["ask_units"])
    if failed and got <= 0:
        raise SwapError("жетоны не пришли, TON вернулся рефандом · " + failed)
    if got <= 0 and not applied:
        try:
            _x = ton.last_exit(row["address"])
        except Exception:
            _x = ""
        raise SwapError("жетоны не пришли, TON вернулся рефандом" + ((" · " + _x) if _x else ""))
    res.update(mint=mint, out_raw=q["ask_units"], filled=got, min_out=q["min_out"])
    return res


def buy_omni(conn, cfg, wallet_id, mint, nano, slip_bps=300):
    import asyncio
    from pytoniq_core import Cell
    import services.omniston as OM

    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    msgs = asyncio.run(OM.build_swap(mint, int(nano), row["address"],
                                     max(300, int(slip_bps or 300)), timeout=4.0))
    total = sum(int(m["value"]) for m in msgs)
    have = int(ton.balance(row["address"]) * NANO)
    if have < total + 5_000_000:
        raise SwapError("мало TON: %.4f, нужно %.4f" % (have / NANO, (total + 5_000_000) / NANO))
    hashes = []
    for m in msgs:
        payload = Cell.one_from_boc(bytes.fromhex(m["payload"]))
        hashes.append(_send(phrase, row["derivation_index"], m["to"], int(m["value"]),
                            payload, row["version"] or "", reserve=1_000_000))
    return {"hash": hashes[0] if hashes else "", "wallet": row["address"]}


def sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps=300):
    """Sell through the Omniston aggregator: jetton in, TON out."""
    import asyncio
    from pytoniq_core import Cell
    import services.omniston as OM

    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    amt = int(amount_raw)
    if amt <= 0:
        raise SwapError("нулевой объём")
    have_tk = token_balance(row["address"], mint)
    if have_tk <= 0:
        raise SwapError("на кошельке нет этого токена")
    amt = min(amt, have_tk)
    msgs = asyncio.run(OM.build_swap(mint, amt, row["address"],
                                     max(300, int(slip_bps or 300)), timeout=6.0,
                                     invert=True))
    total = sum(int(m["value"]) for m in msgs)
    have = int(ton.balance(row["address"]) * NANO)
    if have < total + 5_000_000:
        raise SwapError("мало TON: %.4f, нужно %.4f"
                        % (have / NANO, (total + 5_000_000) / NANO))
    before = have - total
    hashes = []
    for m in msgs:
        payload = Cell.one_from_boc(bytes.fromhex(m["payload"]))
        hashes.append(_send(phrase, row["derivation_index"], m["to"], int(m["value"]),
                            payload, row["version"] or "", reserve=1_000_000))
    h = hashes[0] if hashes else ""
    filled = 0
    cur = before
    t0 = int(time.time()) - 1
    # окно до ~30 с: выплата приходит позже прежних 15 с
    for _j in range(40):
        time.sleep(0.5 if _j < 20 else 1.0)
        _p = _dd_payout(row["address"], t0)
        if _p > 0:
            filled = _p
            break
        try:
            cur = int(ton.balance(row["address"]) * NANO)
        except Exception:
            pass
    if filled == 0:
        # опкод выплаты не увидели — берём любой нерефандный приход
        filled = _dd_in(row["address"], t0)
    if filled == 0:
        # сообщений нет вовсе: если жетон ушёл с кошелька, сделка состоялась
        left = -1
        try:
            left = token_balance(row["address"], mint)
        except Exception:
            left = -1
        if 0 <= left < have_tk:
            filled = max(1, cur - before)
    if filled == 0:
        raise SwapError("TON не пришёл от продажи")
    return {"hash": h, "wallet": row["address"], "filled": filled,
            "out_raw": filled}


CURVE_BUY = 0xcc1a97ae
_PRESALE = {}


def presale_of(mint: str) -> str:
    hit = _PRESALE.get(mint)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    out = ""
    cand = []
    try:
        r = requests.get("https://tonapi.io/v2/accounts/%s/events" % mint,
                         params={"limit": 15}, timeout=8, headers=ton._hdr())
        if r.status_code == 429:
            time.sleep(0.8)
            r = requests.get("https://tonapi.io/v2/accounts/%s/events" % mint,
                             params={"limit": 15}, timeout=8, headers=ton._hdr())
        if r.status_code == 200:
            for e in (r.json() or {}).get("events") or []:
                for a in e.get("actions") or []:
                    op = ((a.get("SmartContractExec") or {}).get("operation") or "")
                    if "Buy" not in op:
                        continue
                    bt = a.get("base_transactions") or []
                    if bt:
                        cand.append(bt[0])
                    if len(cand) >= 4:
                        break
                if len(cand) >= 4:
                    break
    except Exception:
        pass
    if not cand:
        try:
            r2 = requests.get("https://tonapi.io/v2/accounts/%s/events" % mint,
                              params={"limit": 60}, timeout=10, headers=ton._hdr())
            if r2.status_code == 200:
                cnt: dict = {}
                for e in (r2.json() or {}).get("events") or []:
                    for a in e.get("actions") or []:
                        c0 = ((a.get("SmartContractExec") or {}).get("contract")) or {}
                        ad = c0.get("address") or ""
                        if ad and not c0.get("is_wallet"):
                            cnt[ad] = cnt.get(ad, 0) + 1
                if cnt:
                    b0 = max(cnt, key=lambda k: cnt[k])
                    _PRESALE[mint] = (time.time(), b0)
                    return b0
        except Exception:
            pass
    for h in cand:
        try:
            _r = requests.get("https://tonapi.io/v2/blockchain/transactions/%s" % h,
                              timeout=8, headers=ton._hdr())
            if _r.status_code != 200:
                continue
            t = _r.json()
            dst = (t.get("in_msg") or {}).get("destination") or {}
        except Exception:
            continue
        if not dst.get("address") or dst.get("is_wallet"):
            continue
        try:
            out = ton.addr_friendly(dst["address"])
        except Exception:
            out = dst["address"]
        break
    if not out:
        try:
            bonding_data(mint)
        except Exception:
            return ""
        _PRESALE[mint] = (time.time(), mint)
        return mint
    _PRESALE[mint] = (time.time(), out)
    return out


def _msg_ok(h, tries=3):
    """ok / fail / None: состояние транзакции по хешу сообщения."""
    for _ in range(tries):
        try:
            d = ton._get("/v2/blockchain/messages/%s/transaction" % h, None, 2, 0)
        except Exception:
            d = None
        if d:
            cp = (d.get("compute_phase") or {}).get("exit_code")
            ap = (d.get("action_phase") or {}).get("result_code")
            ab = bool((d.get("description") or {}).get("aborted"))
            if ab or (cp not in (None, 0)) or (ap not in (None, 0)):
                return "fail"
            return "ok"
        time.sleep(0.7)
    return None


def buy_curve(conn, cfg, wallet_id, mint, nano, slip_bps=0, quick=False):
    from pytoniq_core import begin_cell

    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    value = int(nano) + 130_000_000
    have = int(ton.balance(row["address"]) * NANO)
    if have < value + 5_000_000:
        raise SwapError("мало TON: %.4f, нужно %.4f" % (have / NANO, (value + 5_000_000) / NANO))
    try:
        base = token_balance(row["address"], mint)
    except Exception:
        base = 0
    to = presale_of(mint)
    if not to:
        raise SwapError("нет контракта пресейла")
    min_out = 1
    try:
        d = bonding_data(mint)
        x, y = int(d[1]), int(d[3])
        if x > 0 and y > 0:
            gross = y * int(nano) // (x + int(nano))
            slip = max(2500 if int(nano) < 50_000_000 else 1000, int(slip_bps or 0))
            min_out = max(1, gross * (10000 - slip) // 10000)
    except Exception:
        pass
    print("curve min", mint, min_out, "value", value)
    qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
    body = (begin_cell().store_uint(CURVE_BUY, 32).store_uint(qid, 64)
            .store_coins(int(nano)).store_coins(int(min_out)).end_cell())
    if quick:
        body0 = (begin_cell().store_uint(CURVE_BUY, 32).store_uint(qid, 64)
                 .store_coins(int(nano)).store_coins(int(min_out)).end_cell())
        h0 = _send(phrase, row["derivation_index"], to, value, body0,
                   row["version"] or "", reserve=1_000_000, me=row["address"], have=have)
        return {"hash": h0, "wallet": row["address"], "filled": 0, "out_raw": 0}
    print("curve body", body.to_boc().hex())
    h = ""
    got = 0
    state = None
    for _att in range(2):
        body = (begin_cell().store_uint(CURVE_BUY, 32).store_uint(qid, 64)
                .store_coins(int(nano)).store_coins(int(min_out)).end_cell())
        r = _send(phrase, row["derivation_index"], to, value, body,
                  row["version"] or "", reserve=1_000_000, me=row["address"], have=have)
        h = r.get("hash") or ""
        sq = int(r.get("seqno") or 0)
        for _j in range(8):
            time.sleep(0.3 if _j < 4 else 0.7)
            try:
                got = token_balance(row["address"], mint) - base
            except Exception:
                got = 0
            if got > 0:
                break
        if got > 0:
            break
        state = _msg_ok(h) if h else None
        if state is None and sq:
            for _ in range(8):
                try:
                    if ton.seqno(row["address"], fresh=True) > sq:
                        state = "ok"
                        break
                except Exception:
                    pass
                time.sleep(1.0)
        if state == "fail":
            break
        if state is None:
            min_out = max(1, min_out // 2)
            print("curve retry", mint, min_out)
            continue
        for _ in range(10):
            time.sleep(1.5)
            try:
                got = token_balance(row["address"], mint) - base
            except Exception:
                got = 0
            if got > 0:
                break
        break
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}


CURVE_SELL = 0xcc1a97af
CURVE_GET = 0x1d388
SELL_GAS = 45_000_000
MIN_SELL_VALUE = 45_000_000


_LITE_LOCK = threading.Lock()
_LITE = {"loop": None, "cli": None}


def _lite_reset():
    with _LITE_LOCK:
        loop, cli = _LITE.get("loop"), _LITE.get("cli")
        _LITE["loop"], _LITE["cli"] = None, None
    if loop and cli:
        try:
            asyncio.run_coroutine_threadsafe(cli.close(), loop).result(5)
        except Exception:
            pass
        try:
            loop.call_soon_threadsafe(loop.stop)
        except Exception:
            pass


def _lite():
    with _LITE_LOCK:
        if _LITE.get("cli") is not None:
            return _LITE["loop"], _LITE["cli"]
        import logging
        logging.getLogger("LiteClient").setLevel(logging.WARNING)
        from pytoniq import LiteClient
        loop = asyncio.new_event_loop()
        threading.Thread(target=loop.run_forever, daemon=True).start()
        cli = LiteClient.from_mainnet_config(trust_level=2, timeout=20)
        asyncio.run_coroutine_threadsafe(cli.connect(), loop).result(30)
        _LITE["loop"], _LITE["cli"] = loop, cli
        return loop, cli


def _nums(stack) -> list:
    out = []
    for it in stack or []:
        v = getattr(it, "value", None)
        if not isinstance(v, int):
            try:
                v = int(it)
            except Exception:
                v = 0
        out.append(int(v))
    return out


def run_get(addr: str, method: str, tries: int = 3):
    """get-метод через liteserver: (exit_code, stack). tonapi на этом геттере не работает."""
    from pytoniq_core import Address as PAddr
    last = None
    for i in range(tries):
        loop, cli = _lite()
        try:
            r = asyncio.run_coroutine_threadsafe(
                cli.run_get_method(PAddr(addr), method, []), loop).result(20)
            if isinstance(r, tuple):
                r = r[-1] if not isinstance(r[0], int) else r[1]
            return list(r or [])
        except Exception as e:
            last = e
            _lite_reset()
    raise SwapError("liteserver: %s" % last)


_BD = {}


def bonding_data(mint: str, ttl: float = 5.0) -> list:
    hit = _BD.get(mint)
    if hit and time.time() - hit[0] < ttl:
        return hit[1]
    d = _nums(run_get(mint, "get_bonding_data"))
    if len(d) < 7:
        raise SwapError("get_bonding_data короткий: %d" % len(d))
    _BD[mint] = (time.time(), d)
    return d


def quote_sell_curve(mint: str, nano: int, slip_bps: int = 200) -> dict:
    d = bonding_data(mint)
    virt_ton, virt_jettons, tax, full_q = d[1], d[3], d[5], d[4]
    if virt_ton <= 0 or virt_jettons <= 0:
        raise SwapError("пустые резервы кривой")
    tax_bps = int(tax)
    if not 0 <= tax_bps < 10000:
        raise SwapError("sellTax вне диапазона: %d" % tax_bps)
    gross = virt_ton * nano // (virt_jettons + nano)
    net = gross * (10000 - tax_bps) // 10000
    min_out = net * (10000 - slip_bps) // 10000
    if min_out <= 0:
        raise SwapError("котировка в пыль: gross=%d" % gross)
    return {"gross": gross, "net": net, "min_out": min_out, "full_q": full_q,
            "value": max(net + SELL_GAS, MIN_SELL_VALUE), "slip": slip_bps}


def sell_curve(conn, cfg, wallet_id, mint, nano, slip_bps=200):
    """Продажа по кривой stonks.pump: 0xcc1a97af на свой jetton-кошелёк.

    value и min_out берутся из get_bonding_data, крупная позиция режется,
    чтобы value каждой части влезал в остаток баланса.
    """
    from pytoniq_core import Address, begin_cell

    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    nano = int(nano)
    if nano <= 0:
        raise SwapError("нулевой объём")
    have_tk = token_balance(row["address"], mint)
    if have_tk <= 0:
        raise SwapError("на кошельке нет этого токена")
    nano = min(nano, have_tk)
    jw = jetton_wallet(row["address"], mint)
    have = int(ton.balance(row["address"]) * NANO)
    budget = have - 2_000_000
    if budget <= MIN_SELL_VALUE:
        raise SwapError("мало TON на газ: %.4f" % (have / NANO))
    left, sold, out, min_total, last = nano, 0, 0, 0, ""
    while left > 0:
        q = quote_sell_curve(mint, left, slip_bps)
        if q["value"] > budget:
            half = left // 2
            if half <= 0:
                raise SwapError("не влезает в баланс: value %d > %d" % (q["value"], budget))
            left = half
            q = quote_sell_curve(mint, left, slip_bps)
            if q["value"] > budget:
                raise SwapError("не влезает в баланс: value %d > %d" % (q["value"], budget))
        qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
        st = None
        for _try in range(2):
            body = (begin_cell().store_uint(CURVE_SELL, 32).store_uint(qid, 64)
                    .store_coins(left).store_address(Address(row["address"]))
                    .store_coins(int(q["min_out"])).end_cell())
            rr = _send(phrase, row["derivation_index"], jw, int(q["value"]), body,
                       row["version"] or "", reserve=1_000_000,
                       me=row["address"], have=have)
            _hh = rr.get("hash") or ""
            if isinstance(_hh, dict):
                _hh = _hh.get("hash") or ""
            st = _msg_ok(_hh) if _hh else None
            if st is None:
                _sq = int(rr.get("seqno") or 0)
                for _i in range(8):
                    try:
                        if _sq and ton.seqno(row["address"], fresh=True) > _sq:
                            st = "ok"
                            break
                    except Exception:
                        pass
                    time.sleep(1.0)
            if st == "ok":
                last = rr
                break
            if st == "fail":
                raise SwapError("кривая: часть не прошла")
        if st != "ok":
            raise SwapError("кривая: отправка не подтвердилась")
        sold += left
        out += int(q["net"])
        min_total += int(q["min_out"])
        budget -= int(q["value"])
        left = nano - sold
    got = have_tk
    for _ in range(3):
        time.sleep(1.5)
        try:
            got = token_balance(row["address"], mint)
        except Exception:
            continue
        if got < have_tk:
            break
    return {"hash": last, "wallet": row["address"], "left_raw": got, "mint": mint,
            "out_raw": out, "sold_raw": sold, "min_out": min_total, "sell_curve": True}


_CURVE_C = {}


def is_curve(mint: str) -> bool:
    hit = _CURVE_C.get(mint)
    if hit and time.time() - hit[0] < 120:
        return hit[1]
    try:
        bonding_data(mint)
    except SwapError:
        _CURVE_C[mint] = (time.time(), False)
        return False
    except Exception:
        return bool(hit and hit[1])
    _CURVE_C[mint] = (time.time(), True)
    return True

def quote_sell(mint, amount_raw, slip_bps=SLIP_BPS):
    _u = int(slip_bps or 0)
    slip_bps = 500 if _u <= 0 else min(_u, 2000)
    d = _sim_best(mint, TON_ASSET, amount_raw, slip_bps, None, mint)
    gp = d.get("gas_params") or {}
    fwd = _gas(gp, FWD_J2T)
    est = int(gp.get("estimated_gas_consumption") or 0)
    return {"ask_units": int(d["ask_units"]), "min_out": _min_out(d, slip_bps),
            "router": d["router_address"], "ask_wallet": d["ask_jetton_wallet"],
            "fwd": fwd, "ver": int((d.get("router") or {}).get("major_version") or 2),
            "value": fwd + 25_000_000}


def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS):
    _v0 = _venue(mint)
    if _v0 == "presale":
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    if _v0 == "dex":
        return sell_dex(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    if _v0 == "dedust":
        try:
            return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
        except SwapError as _ve:
            if "вольта" not in str(_ve):
                raise
            _VENUE.pop(mint, None)
            return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    if _v0 == "omni":
        try:
            return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
        except Exception:
            _VENUE.pop(mint, None)
            _pp = ""
            try:
                _pp = _dd_pair(mint)
            except Exception:
                _pp = ""
            if not _pp:
                raise
            return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    row, phrase = _phrase(conn, cfg, wallet_id)
    if int(amount_raw) <= 0:
        raise SwapError("нулевой объём")
    try:
        q = quote_sell(mint, amount_raw, slip_bps)
    except Exception as _e:
        try:
            if dedust_pool(mint):
                return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
        except SwapError:
            raise
        except Exception:
            pass
        try:
            return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
        except Exception:
            pass
        try:
            bonding_data(mint)
        except Exception:
            raise _e
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    try:
        have = int(ton.balance(row["address"]) * NANO)
    except Exception:
        have = 1 << 62
    if have < int(q["value"]) + 1_000_000:
        v = have - 1_000_000
        if v < int(q["fwd"]) + 20_000_000:
            raise SwapError("мало TON: %.4f, нужно %.4f" % (have / NANO, (int(q["value"]) + 1_000_000) / NANO))
        q["value"] = v
    owner_wallet = ""
    for _ in range(3):
        try:
            owner_wallet = jetton_wallet(row["address"], mint)
            break
        except Exception:
            time.sleep(0.5)
    if not owner_wallet:
        raise SwapError("не удалось получить jetton-кошелёк")
    if int(q.get("ver") or 2) == 1:
        body = _swap_body_v1(row["address"], q["min_out"], q["ask_wallet"])
    else:
        _src = ""
        try:
            _pr = conn.execute(
                "SELECT source FROM positions WHERE wallet_id = ? AND mint = ?"
                " AND status = 'open' ORDER BY id DESC LIMIT 1",
                (wallet_id, mint)).fetchone()
            _src = ((_pr["source"] if _pr else "") or "")
        except Exception:
            _src = ""
        _rf = 0 if _src in ("снайп", "деплойер") else int(FEE_BPS or 0)
        body = _swap_body(row["address"], q["min_out"], q["ask_wallet"],
                          referral=REFERRAL, ref_fee=_rf, fwd_gas=q.get("fwd") or 0)
    payload = _transfer(q["router"], amount_raw, row["address"], q["fwd"], body)
    res = _send(phrase, row["derivation_index"], owner_wallet, q["value"], payload,
          row["version"] or "", reserve=1_000_000)
    res.update(mint=mint, out_raw=q["ask_units"], min_out=q["min_out"])
    return res
def withdraw(conn, cfg, wallet_id, to, nano):
    row, phrase = _phrase(conn, cfg, wallet_id)
    nano = int(nano)
    if nano <= 0:
        raise SwapError("нулевой объём")
    to = ton.raw(ton.addr_friendly(to))
    bounce = True
    try:
        _acc = ton._get("/v2/accounts/%s" % to, None, 2, 0) or {}
        if (_acc.get("status") or "") in ("uninit", "nonexist", "non-existing"):
            bounce = False
    except Exception:
        pass
    st = None
    for _try in range(2):
        r = _send(phrase, row["derivation_index"], to, nano, None, row["version"] or "",
                  bounce=bounce)
        h = r.get("hash") or ""
        if isinstance(h, dict):
            h = h.get("hash") or ""
        st = _msg_ok(h) if h else None
        if st is None:
            sq = int(r.get("seqno") or 0)
            for _i in range(8):
                try:
                    if sq and ton.seqno(row["address"], fresh=True) > sq:
                        st = "ok"
                        break
                except Exception:
                    pass
                time.sleep(1.0)
        if st == "ok":
            return r
        if st == "fail":
            raise SwapError("перевод не прошёл")
    raise SwapError("перевод не подтвердился")


def token_balance(addr, mint):
    last = None
    for i in range(3):
        try:
            d = ton._get("/v2/accounts/%s/jettons/%s" % (ton.raw(addr), ton.raw(mint)),
                         ttl=0, attempts=2)
            if d is not None:
                return int(d.get("balance") or 0)
            break
        except Exception as e:
            last = e
            time.sleep(0.6 * (i + 1))
    m = ton.addr_friendly(mint)
    for i in range(2):
        try:
            for j in ton.jettons(addr):
                if ton.addr_friendly(j["mint"]) == m:
                    return int(j["amount"])
            return 0
        except Exception as e:
            last = e
            time.sleep(0.6 * (i + 1))
    if last is not None:
        raise last
    return 0

def token_meta(mint):
    d = ton._get(f"/v2/jettons/{ton.raw(mint)}", ttl=60) or {}
    md = d.get("metadata") or {}
    h = int(d.get("holders_count") or 0)
    if not h:
        try:
            hd = ton._get(f"/v2/jettons/{ton.raw(mint)}/holders",
                          {"limit": 1, "offset": 0}, ttl=120) or {}
            h = int(hd.get("total") or 0)
        except Exception:
            h = 0
    return {"name": md.get("name") or "", "symbol": md.get("symbol") or "",
            "image": md.get("image") or "", "decimals": int(md.get("decimals") or 9),
            "holders": h}


def sell_pct(conn, cfg, wallet_id, mint, pct, slip_bps=SLIP_BPS):
    row, _ = _phrase(conn, cfg, wallet_id)
    have = _bal_retry(row["address"], mint)
    if have <= 0:
        raise SwapError("на кошельке нет этого токена")
    pr = conn.execute(
        "SELECT amount_raw FROM positions WHERE wallet_id = ? AND mint = ?"
        " AND status = 'open' ORDER BY id DESC LIMIT 1", (wallet_id, mint)).fetchone()
    pos_amt = int((pr["amount_raw"] if pr else 0) or 0)
    base = min(pos_amt, have) if pos_amt > 0 else have
    amount = base if pct >= 100 else max(1, base * pct // 100)
    if amount > have:
        amount = have
    return sell(conn, cfg, wallet_id, mint, amount, slip_bps)
