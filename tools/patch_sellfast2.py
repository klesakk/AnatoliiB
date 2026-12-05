from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
if '_msg_ok(_hh, 2)' in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''            for _i in range(10):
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
            if st is None:''',
    '''            st = _msg_ok(_hh, 2) if _hh else None
            if st is None:''', "confirm back")

sub('''    got = have_tk
    for _ in range(6):
        time.sleep(0.6)''',
    '''    got = have_tk
    for _ in range(3):
        time.sleep(0.6)''', "tail short")

p.write_text(s, encoding="utf-8")
print("ok")
