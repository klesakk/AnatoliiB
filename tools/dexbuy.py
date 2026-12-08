import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
if "def buy_dex(" not in s:
    a = "def buy(conn, cfg, wallet_id, mint, nano, slip_bps=SLIP_BPS, quick=False, have_hint=0):\n"
    assert s.count(a) == 1, ("a", s.count(a))
    block = '''def _raw(addr: str) -> str:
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


def _is_curve(mint: str) -> bool:
    """True when the jetton master itself answers curve buy messages."""
    hit = _CURVE_MEM.get(mint)
    if hit is not None:
        return hit
    res = False
    r = _raw(mint)
    if r:
        try:
            import base64
            from pytoniq_core import Cell
            resp = requests.get("https://toncenter.com/api/v3/transactions",
                                params={"account": r, "limit": 10, "include_msg_body": "true"},
                                timeout=6)
            for t in ((resp.json() or {}).get("transactions") or []):
                b = ((t.get("in_msg") or {}).get("message_content") or {}).get("body") or ""
                if not b:
                    continue
                try:
                    c = Cell.one_from_boc(base64.b64decode(b + "=" * (-len(b) % 4)))
                except Exception:
                    continue
                s0 = c.begin_parse()
                if s0.remaining_bits >= 32 and s0.load_uint(32) == DEX_BUY:
                    res = True
                    break
        except Exception:
            res = False
    if len(_CURVE_MEM) > 2000:
        _CURVE_MEM.clear()
    _CURVE_MEM[mint] = res
    return res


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
    slip = max(100, int(slip_bps or 300))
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


'''
    s = s.replace(a, block + a, 1)
    b = ('    if (row["chain"] or "sol") != "ton":\n'
         '        raise SwapError("кошелёк не TON")\n'
         '    q = quote_buy(mint, nano, slip_bps, quick)\n')
    assert s.count(b) == 1, ("b", s.count(b))
    s = s.replace(b, ('    if (row["chain"] or "sol") != "ton":\n'
                      '        raise SwapError("кошелёк не TON")\n'
                      '    try:\n'
                      '        if _is_curve(mint):\n'
                      '            return buy_dex(conn, cfg, wallet_id, mint, nano, slip_bps, quick)\n'
                      '    except SwapError:\n'
                      '        raise\n'
                      '    except Exception:\n'
                      '        pass\n'
                      '    q = quote_buy(mint, nano, slip_bps, quick)\n'), 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
