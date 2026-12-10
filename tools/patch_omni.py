p = "services/omniston.py"
s = open(p).read()
old = '''async def build_swap(mint: str, nano: int, wallet: str,
                     slip_pips: int = 1500, timeout: float = 8.0) -> list:'''
assert s.count(old) == 1
s = s.replace(old, '''async def build_swap(mint: str, nano: int, wallet: str,
                     slip_pips: int = 1500, timeout: float = 8.0,
                     invert: bool = False) -> list:''')
old = '''                "input_asset": NATIVE,
                "output_asset": _asset(mint),'''
assert s.count(old) == 1
s = s.replace(old, '''                "input_asset": _asset(mint) if invert else NATIVE,
                "output_asset": NATIVE if invert else _asset(mint),''')
open(p, "w").write(s)

p = "services/ton_trading.py"
s = open(p).read()
old = '''    return {"hash": hashes[0] if hashes else "", "wallet": row["address"]}


CURVE_BUY = 0xcc1a97ae'''
assert s.count(old) == 1
new = '''    return {"hash": hashes[0] if hashes else "", "wallet": row["address"]}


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
    got = 0
    left = False
    for _j in range(12):
        time.sleep(0.6 if _j < 6 else 1.2)
        try:
            cur = int(ton.balance(row["address"]) * NANO)
        except Exception:
            continue
        if cur < have - 1_000_000:
            left = True
            got = cur - before
        if left and got > 0:
            break
    if got <= 0:
        raise SwapError("TON не пришёл от продажи dedust")
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}


CURVE_BUY = 0xcc1a97ae'''
s = s.replace(old, new)

old = '''        except Exception:
            pass
        try:
            bonding_data(mint)'''
assert s.count(old) == 1
new = '''        except Exception:
            pass
        try:
            return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
        except Exception:
            pass
        try:
            bonding_data(mint)'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
