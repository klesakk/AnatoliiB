from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
if "_now = token_balance" in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''            st = _msg_ok(_hh) if _hh else None
            if st is None:
                _sq = int(rr.get("seqno") or 0)
                for _i in range(8):
                    try:
                        if _sq and ton.seqno(row["address"], fresh=True) > _sq:
                            st = "ok"
                            break
                    except Exception:
                        pass
                    time.sleep(1.0)''',
    '''            for _i in range(10):
                time.sleep(0.6)
                try:
                    _now = token_balance(row["address"], mint)
                except Exception:
                    continue
                if _now < have_tk:
                    st = "ok"
                    break
            if st != "ok":
                st = _msg_ok(_hh, 1) if _hh else None
            if st is None:
                _sq = int(rr.get("seqno") or 0)
                for _i in range(6):
                    try:
                        if _sq and ton.seqno(row["address"], fresh=True) > _sq:
                            st = "ok"
                            break
                    except Exception:
                        pass
                    time.sleep(0.8)''', "confirm")

sub('''    got = have_tk
    for _ in range(3):
        time.sleep(1.5)
        try:
            got = token_balance(row["address"], mint)
        except Exception:
            continue
        if got < have_tk:
            break''',
    '''    got = have_tk
    for _ in range(6):
        time.sleep(0.6)
        try:
            got = token_balance(row["address"], mint)
        except Exception:
            continue
        if got < have_tk:
            break''', "tail")

p.write_text(s, encoding="utf-8")
print("ok")
