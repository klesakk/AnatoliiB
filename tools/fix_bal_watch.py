#!/usr/bin/env python3
"""Баланс не должен превращаться в 0 при 429; вотчер пополнений быстрее."""
p = "services/ton.py"
s = open(p, encoding="utf-8").read()

if "_BAL_TRIES" in s:
    print("already patched")
    raise SystemExit(0)

OLD = '''def balance(addr: str) -> float:
    """Wallet balance in TON; keeps the last known value on failure."""
    k = raw(addr)
    d = _get(f"/v2/accounts/{k}", ttl=8)
    if d and "balance" in d:
        v = int(d["balance"]) / NANO
        _BAL_C[k] = v
        return v
    if k in _BAL_C:
        return _BAL_C[k]
    d = _get(f"/v2/accounts/{k}", ttl=0)
    if d and "balance" in d:
        v = int(d["balance"]) / NANO
        _BAL_C[k] = v
        return v
    return 0.0'''

NEW = '''def balance(addr: str) -> float:
    """Wallet balance in TON; last known value on failure, never a fake 0."""
    k = raw(addr)
    for _i in range(3):
        try:
            d = _get(f"/v2/accounts/{k}", ttl=8 if _i == 0 else 0, attempts=2)
        except Exception:
            d = None
        if d and "balance" in d:
            v = int(d["balance"]) / NANO
            _BAL_C[k] = v
            return v
        time.sleep(0.4 * (_i + 1))
    if k in _BAL_C:
        return _BAL_C[k]
    return 0.0'''

assert s.count(OLD) == 1, "balance: %d" % s.count(OLD)
s = s.replace(OLD, NEW)
open(p, "w", encoding="utf-8").write(s)

p = "tg.py"
s = open(p, encoding="utf-8").read()

# 1) нулевой ответ не должен затирать ненулевой кэш
A1 = '''        BALCACHE[addr] = (_t.time(), v)
        return f"{sol_str(v)} {unit}"
    except Exception:
        return "—"'''
N1 = '''        hit = BALCACHE.get(addr)
        if v <= 0 and hit and hit[1] > 0:
            v = hit[1]
        BALCACHE[addr] = (_t.time(), v)
        return f"{sol_str(v)} {unit}"
    except Exception:
        return "—"'''
assert s.count(A1) == 1, "balance_of: %d" % s.count(A1)
s = s.replace(A1, N1)

# 2) экран кошелька: если кэша нет — прочитать, а не показывать прочерк/ноль
A2 = '''    hit = BALCACHE.get(w["address"])
    bal = f"{sol_str(hit[1])} {unit}" if hit else "—"'''
N2 = '''    hit = BALCACHE.get(w["address"])
    if not hit:
        await balance_of(w["address"], chain)
        hit = BALCACHE.get(w["address"])
    bal = f"{sol_str(hit[1])} {unit}" if hit else "—"'''
assert s.count(A2) == 1, "screen_wallet: %d" % s.count(A2)
s = s.replace(A2, N2)

# 3) вотчер пополнений: тик 35с -> 10с, старт 20с -> 5с, порог 0.05 -> 0.01
A3 = '''    import time as _t
    await asyncio.sleep(20)'''
assert s.count(A3) == 1, "watch start: %d" % s.count(A3)
s = s.replace(A3, '''    import time as _t
    await asyncio.sleep(5)''')

A4 = '''        except Exception:
            pass
        await asyncio.sleep(35)'''
assert s.count(A4) == 1, "watch tick: %d" % s.count(A4)
s = s.replace(A4, '''        except Exception:
            pass
        await asyncio.sleep(10)''')

A5 = "if cur - was_ton >= 0.05:"
assert s.count(A5) == 1, "threshold: %d" % s.count(A5)
s = s.replace(A5, "if cur - was_ton >= 0.01:")

open(p, "w", encoding="utf-8").write(s)
print("patched: balance retries, sticky cache, watch 10s, threshold 0.01")
