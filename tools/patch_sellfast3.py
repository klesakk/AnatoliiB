from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
if "have_tk=0" in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''def sell_curve(conn, cfg, wallet_id, mint, nano, slip_bps=200):''',
    '''def sell_curve(conn, cfg, wallet_id, mint, nano, slip_bps=200, have_tk=0):''',
    "sig")

sub('''    have_tk = token_balance(row["address"], mint)
    if have_tk <= 0:''',
    '''    have_tk = int(have_tk or 0) or token_balance(row["address"], mint)
    if have_tk <= 0:''', "have")

sub('''    got = have_tk
    for _ in range(3):
        time.sleep(0.6)''',
    '''    got = have_tk
    time.sleep(0.5)''', "tail")

sub('''def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS):
    if is_curve(mint):
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps)''',
    '''def sell(conn, cfg, wallet_id, mint, amount_raw, slip_bps=SLIP_BPS, have_tk=0):
    if is_curve(mint):
        return sell_curve(conn, cfg, wallet_id, mint, amount_raw, slip_bps, have_tk)''',
    "sell sig")

sub('''def sell_pct(conn, cfg, wallet_id, mint, pct, slip_bps=SLIP_BPS):
    row, _ = _phrase(conn, cfg, wallet_id)
    have = _bal_retry(row["address"], mint)
    if have <= 0:
        raise SwapError("на кошельке нет этого токена")
    pr = conn.execute(
        "SELECT amount_raw FROM positions WHERE wallet_id = ? AND mint = ?"
        " AND status = 'open' ORDER BY id DESC LIMIT 1", (wallet_id, mint)).fetchone()
    pos_amt = int((pr["amount_raw"] if pr else 0) or 0)
    base = min(pos_amt, have) if pos_amt > 0 else have''',
    '''def sell_pct(conn, cfg, wallet_id, mint, pct, slip_bps=SLIP_BPS):
    row, _ = _phrase(conn, cfg, wallet_id)
    pr = conn.execute(
        "SELECT amount_raw FROM positions WHERE wallet_id = ? AND mint = ?"
        " AND status = 'open' ORDER BY id DESC LIMIT 1", (wallet_id, mint)).fetchone()
    pos_amt = int((pr["amount_raw"] if pr else 0) or 0)
    have = pos_amt if pos_amt > 0 else _bal_retry(row["address"], mint)
    if have <= 0:
        raise SwapError("на кошельке нет этого токена")
    base = min(pos_amt, have) if pos_amt > 0 else have''', "sell_pct")

sub('''    return sell(conn, cfg, wallet_id, mint, amount, slip_bps)''',
    '''    return sell(conn, cfg, wallet_id, mint, amount, slip_bps, base)''', "pass")

sub('''                uninit = False
                _tm.sleep(1.5)''',
    '''                uninit = False
                _tm.sleep(0.8)''', "backoff")

p.write_text(s, encoding="utf-8")
print("ok")
