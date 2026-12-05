from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
if "_jw_cached" in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''def jetton_wallet(owner, jetton):
    d = ton._get(f"/v2/accounts/{ton.raw(owner)}/jettons/{ton.raw(jetton)}", ttl=5)
    a = (d or {}).get("address") or ((d or {}).get("wallet_address") or {}).get("address")
    if not a:
        raise SwapError("jetton-кошелёк не найден")
    return Address(a).to_str()''',
    '''def jetton_wallet(owner, jetton):
    d = ton._get(f"/v2/accounts/{ton.raw(owner)}/jettons/{ton.raw(jetton)}", ttl=5)
    a = (d or {}).get("address") or ((d or {}).get("wallet_address") or {}).get("address")
    if not a:
        raise SwapError("jetton-кошелёк не найден")
    return Address(a).to_str()


_JW: dict = {}


def _jw_cached(owner, jetton):
    k = (owner, jetton)
    hit = _JW.get(k)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    v = jetton_wallet(owner, jetton)
    if len(_JW) > 500:
        _JW.clear()
    _JW[k] = (time.time(), v)
    return v''', "jw cache")

sub('''    jw = jetton_wallet(row["address"], mint)''',
    '''    jw = _jw_cached(row["address"], mint)''', "use cache")

sub('''            st = _msg_ok(_hh, 2) if _hh else None''',
    '''            st = _msg_ok(_hh, 1) if _hh else None''', "one try")

sub('''    got = have_tk
    time.sleep(0.5)
    try:
        got = token_balance(row["address"], mint)
    except Exception:
        got = have_tk''',
    '''    got = have_tk - sold''', "no tail")

p.write_text(s, encoding="utf-8")
print("ok")
