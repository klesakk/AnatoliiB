from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''                try:
                    r = TT.buy(c, cfg, wid, mint, lamports, slip)
                except Exception:''',
    '''                try:
                    if TT.is_curve(mint):
                        r = TT.buy_curve(c, cfg, wid, mint, lamports, slip, quick=True)
                    else:
                        r = TT.buy(c, cfg, wid, mint, lamports, slip, quick=True)
                except Exception:''', "buy call")

sub('''                got = int(r.get("filled") or r["out_raw"])''',
    '''                got = int(r.get("filled") or r.get("out_raw") or 0)''', "got")

sub('''                for _ in range(6):
                    try:
                        _have = TT.token_balance(_w["address"], mint)
                    except Exception:
                        _have = 0
                    if _have > 0:
                        break
                    time.sleep(2)''',
    '''                for _ in range(14):
                    try:
                        _have = TT.token_balance(_w["address"], mint)
                    except Exception:
                        _have = 0
                    if _have > 0:
                        break
                    time.sleep(0.7)''', "poll")

sub('''                _ep = Pos.entry_price(int(lamports), got, _dec)''',
    '''                got = int(_have or got)
                _ep = Pos.entry_price(int(lamports), got, _dec)''', "entry")

sub('''                return "ton:" + (r.get("hash") or r["wallet"]), int(r["out_raw"]), _pid''',
    '''                return "ton:" + (r.get("hash") or r["wallet"]), got, _pid''', "ret")

p.write_text(s, encoding="utf-8")
print("ok")
