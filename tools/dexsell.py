import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
if "def sell_dex(" not in s:
    a = "def buy(conn, cfg, wallet_id, mint, nano, slip_bps=SLIP_BPS, quick=False, have_hint=0):\n"
    assert s.count(a) == 1, ("a", s.count(a))
    block = '''DEX_SELL = 0x68e870fe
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


'''
    s = s.replace(a, block + a, 1)
    b = ('def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS):\n'
         '    if is_curve(mint):\n')
    assert s.count(b) == 1, ("b", s.count(b))
    s = s.replace(b, ('def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS):\n'
                      '    try:\n'
                      '        if _is_curve(mint):\n'
                      '            return sell_dex(conn, cfg, wallet_id, mint, amount_raw, slip_bps)\n'
                      '    except SwapError:\n'
                      '        raise\n'
                      '    except Exception:\n'
                      '        pass\n'
                      '    if is_curve(mint):\n'), 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
