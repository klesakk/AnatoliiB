#!/usr/bin/env python3
"""Direct DeDust: pool lookup, quote, buy via native vault, sell via jetton vault."""
import pathlib, subprocess

P = pathlib.Path("services/ton_trading.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")


def sub(old, new, tag):
    global src
    if new in src:
        print("уже есть:", tag)
        return
    n = src.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new, 1)
    print("вставлено:", tag)


BLOCK = '''DEDUST_FACTORY = "EQBfBWT7X2BHg9tXAxzhz2aKiNTU1tpt5NsiK0uSDW_YAJ67"
DEDUST_VAULT_TON = "0:A62E788FB042F86DF044EB1205E0FC7695C227A164B65895B834F1EB29DE570B"
OP_VAULT_NATIVE = 0xea06185d
OP_VAULT_JETTON = 0xe3a0d482
DD_GAS = 200_000_000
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
    return (begin_cell().store_uint(1, 4).store_int(a.wc, 8)
            .store_buffer(a.hash).end_cell())


def _dd_addr(stack) -> str:
    for it in stack or []:
        v = getattr(it, "value", it)
        try:
            return ton.addr_friendly(str(v))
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
    if len(_DD_VAULT) > 300:
        _DD_VAULT.clear()
    _DD_VAULT[mint] = (time.time(), out)
    return out


def _dd_reserves(pool: str):
    """(ton, jetton) reserves in 18-dec scale; TON side is detected, not assumed."""
    st = run_get_args(pool, "get_assets", [])
    sides = []
    for it in st:
        c = getattr(it, "value", it)
        try:
            sides.append(c.begin_parse().load_uint(4))
        except Exception:
            sides.append(-1)
    r = _nums(run_get_args(pool, "get_reserves", []))
    if len(r) < 2 or sorted(sides) != [0, 1]:
        raise SwapError("dedust: резервы не читаются")
    return (r[0], r[1]) if sides[0] == 0 else (r[1], r[0])


def _dd_quote(pool: str, in_mint: str, amount: int) -> int:
    """Expected output in 18-dec scale. estimate_swap_out, reserves as fallback."""
    amt = int(amount)
    try:
        st = _nums(run_get_args(pool, "estimate_swap_out", [_dd_asset(in_mint), amt]))
        if len(st) >= 3 and st[1] > 0:
            return int(st[1])
    except Exception:
        pass
    rt, rj = _dd_reserves(pool)
    if rt <= 0 or rj <= 0:
        raise SwapError("dedust: пустые резервы")
    if in_mint:
        amt = amt * NANO
        return int(rj * amt * 9900 // (rt * 10000 + amt * 9900))
    return int(rt * amt * 9900 // (rj * 10000 + amt * 9900))


def _dd_params():
    from pytoniq_core import begin_cell
    return (begin_cell().store_uint(int(time.time()) + 600, 32)
            .store_address(None).store_address(None)
            .store_maybe_ref(None).store_maybe_ref(None).end_cell())


def buy_dedust(conn, cfg, wallet_id, mint, nano, slip_bps=300, quick=False):
    """Buy on DeDust through the native vault (op 0xea06185d)."""
    from pytoniq_core import begin_cell, Address
    row, phrase = _phrase(conn, cfg, wallet_id)
    if (row["chain"] or "sol") != "ton":
        raise SwapError("кошелёк не TON")
    pool = dedust_pool(mint)
    if not pool:
        raise SwapError("нет пула dedust")
    nano = int(nano)
    slip = max(2500 if nano < 50_000_000 else 500, int(slip_bps or 300))
    out = _dd_quote(pool, "", nano)
    limit = max(1, out * (10000 - slip) // 10000)
    value = nano + DD_GAS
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
            .store_ref(_dd_params()).end_cell())
    r = _send(phrase, row["derivation_index"], ton.addr_friendly(DEDUST_VAULT_TON),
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
    out = _dd_quote(pool, mint, amt)
    min_out = max(1, out * (10000 - slip) // 10000)
    payload = (begin_cell().store_uint(OP_VAULT_JETTON, 32)
               .store_address(Address(pool)).store_uint(0, 1)
               .store_coins(min_out).store_maybe_ref(None)
               .store_ref(_dd_params()).end_cell())
    jw = jetton_wallet(row["address"], mint)
    body = _transfer(jv, amt, row["address"], DD_GAS, payload)
    try:
        have = int(ton.balance(row["address"]) * NANO)
    except Exception:
        have = 0
    before = have
    r = _send(phrase, row["derivation_index"], jw, DD_GAS + 50_000_000, body,
              row["version"] or "", reserve=1_000_000,
              me=row["address"], have=have)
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
    if got <= 0:
        raise SwapError("TON не пришёл от продажи dedust")
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}


'''

sub('def _venue(mint: str) -> str:\n', BLOCK + 'def _venue(mint: str) -> str:\n', "блок dedust")

sub('''    v = ""
    ops = _ops_of(mint)
    if ops & {DEX_BUY, DEX_SELL}:
        v = "dex"
    elif ops:
        v = "presale"
''',
'''    v = ""
    ops = _ops_of(mint)
    if ops & {DEX_BUY, DEX_SELL}:
        v = "dex"
    elif ops:
        v = "presale"
    else:
        try:
            if dedust_pool(mint):
                v = "dedust"
        except Exception:
            v = ""
''', "_venue: dedust")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
