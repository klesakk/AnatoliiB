from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub('''                _pid = _pc.lastrowid
                try:
                    r = TT.buy(c, cfg, wid, mint, lamports, slip)''',
'''                _pid = _pc.lastrowid
                _b0 = 0
                try:
                    _wa = c.execute("SELECT address FROM wallets WHERE id = ?", (wid,)).fetchone()
                    _b0 = TT.token_balance(_wa["address"], mint)
                except Exception:
                    _b0 = 0
                try:
                    r = TT.buy(c, cfg, wid, mint, lamports, slip)''', "base read")

sub("                        _have = TT.token_balance(_w[\"address\"], mint)",
    "                        _have = TT.token_balance(_w[\"address\"], mint) - _b0", "delta")

sub('''                _ep = Pos.entry_price(int(lamports), got, _dec)
                c.execute(
                    "UPDATE positions SET amount_raw = ?, amount_start = ?, spent_start = ?,"
                    " entry_price = ?, token_decimals = ?, status = 'open' WHERE id = ?",
                    (got, got, int(lamports), _ep, _dec, _pid))''',
'''                _ep = Pos.entry_price(int(lamports), _have, _dec)
                c.execute(
                    "UPDATE positions SET amount_raw = ?, amount_start = ?, spent_start = ?,"
                    " entry_price = ?, token_decimals = ?, base_bal = ?, status = 'open'"
                    " WHERE id = ?",
                    (_have, _have, int(lamports), _ep, _dec, _b0, _pid))''', "store")
p.write_text(s, encoding="utf-8")
print("written")
