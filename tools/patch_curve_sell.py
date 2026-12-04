import pathlib

T = pathlib.Path("services/ton_trading.py")
N = pathlib.Path("services/ton.py")

s = N.read_text(encoding="utf-8")
if "if not KEY:" not in s:
    old = 'KEY = os.environ.get("TON_API_KEY", "")\n'
    assert s.count(old) == 1, "KEY"
    s = s.replace(old, old + '''if not KEY:
    try:
        with open(".env", encoding="utf-8") as fh:
            for _line in fh:
                if _line.startswith("TON_API_KEY="):
                    KEY = _line.split("=", 1)[1].strip()
                    break
    except Exception:
        pass
''')
if "def run_method(" not in s:
    old = "\n\ndef send_boc(boc: bytes) -> str:\n"
    assert s.count(old) == 1, "send_boc anchor"
    s = s.replace(old, '''

def run_method(addr: str, method: int, ttl: float = 0.0) -> list:
    ck = ("method", addr, method)
    if ttl:
        hit = _CACHE.get(ck)
        if hit and time.time() - hit[0] < ttl:
            return hit[1]
    _wait()
    r = requests.post(BASE + f"/v2/blockchain/accounts/{raw(addr)}/methods/{method}",
                      headers=_hdr(), json={"args": []}, timeout=8)
    if r.status_code != 200:
        raise TonError(f"method {method}: {r.status_code}")
    out = []
    for it in ((r.json() or {}).get("stack") or []):
        v = it.get("num")
        out.append(int(v, 16) if isinstance(v, str) else int(v or 0))
    if ttl:
        _CACHE[ck] = (time.time(), out)
    return out

def send_boc(boc: bytes) -> str:
''')
N.write_text(s, encoding="utf-8")

s = T.read_text(encoding="utf-8")
if "def quote_sell_curve(" in s:
    print("already patched")
    raise SystemExit(0)

old = '''def _pick(phrase, index, version):
    order = []'''
assert s.count(old) == 1, "_pick head"
s = s.replace(old, '''def _pick(phrase, index, version, addr_hint="", have_hint=0):
    if addr_hint and version:
        try:
            a = wallet.ton_address(phrase, index, version)
        except Exception:
            a = ""
        if a and ton.addr_friendly(a) == ton.addr_friendly(addr_hint):
            return version, a, int(have_hint or 0) or int(ton.balance(a) * NANO)
    order = []''')

old = '''def _send(phrase, index, to_addr, value, payload, version="v4r2", reserve=TON_RESERVE):
    version, me, have = _pick(phrase, index, version)'''
assert s.count(old) == 1, "_send"
s = s.replace(old, '''def _send(phrase, index, to_addr, value, payload, version="v4r2", reserve=TON_RESERVE,
          me="", have=0):
    version, me, have = _pick(phrase, index, version, me, have)''')

old = 'CURVE_SELL = 0xcc1a97af\n'
assert s.count(old) == 1, "CURVE_SELL"
start = s.index(old)
end = s.index("def quote_sell(mint, amount_raw, slip_bps=SLIP_BPS):")
s = s[:start] + '''CURVE_SELL = 0xcc1a97af
CURVE_GET = 0x1d388
SELL_GAS = 40_000_000


def bonding_data(mint: str) -> list:
    d = ton.run_method(mint, CURVE_GET, ttl=3)
    if not d or len(d) < 7:
        raise SwapError("get_bonding_data не отвечает")
    return d


def quote_sell_curve(mint: str, nano: int, slip_bps: int = 200) -> dict:
    d = bonding_data(mint)
    virt_ton, virt_jettons, tax, full_q = d[1], d[3], d[5], d[4]
    if virt_ton <= 0 or virt_jettons <= 0:
        raise SwapError("пустые резервы кривой")
    tax_bps = int(tax) * 10
    if not 0 <= tax_bps < 10000:
        raise SwapError("sellTax вне диапазона: %d" % tax_bps)
    gross = virt_ton * nano // (virt_jettons + nano)
    net = gross * (10000 - tax_bps) // 10000
    min_out = net * (10000 - slip_bps) // 10000
    if min_out <= 0:
        raise SwapError("котировка в пыль: gross=%d" % gross)
    return {"gross": gross, "net": net, "min_out": min_out, "full_q": full_q,
            "value": net + SELL_GAS, "slip": slip_bps}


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
    if budget <= SELL_GAS:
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
        body = (begin_cell().store_uint(CURVE_SELL, 32).store_uint(qid, 64)
                .store_coins(left).store_address(Address(row["address"]))
                .store_coins(int(q["min_out"])).end_cell())
        last = _send(phrase, row["derivation_index"], jw, int(q["value"]), body,
                     row["version"] or "", reserve=1_000_000,
                     me=row["address"], have=have)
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


def is_curve(mint: str) -> bool:
    try:
        return presale_of(mint) == ton.addr_friendly(mint)
    except Exception:
        return False


''' + s[end:]

old = '''    try:
        if presale_of(mint) == ton.addr_friendly(mint):
            return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
    except Exception:
        pass
'''
assert s.count(old) == 1, "sell branch"
s = s.replace(old, '''    if is_curve(mint):
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
''')

T.write_text(s, encoding="utf-8")
print("patched")
