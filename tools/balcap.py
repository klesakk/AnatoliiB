"""Keep the last known balance on transient RPC failures."""
p = "/opt/pumprdr/services/ton.py"
s = open(p).read()

a = '''def balance(addr: str) -> float:
    d = _get(f"/v2/accounts/{raw(addr)}", ttl=8)
    return int(d["balance"]) / NANO if d else 0.0'''
assert s.count(a) == 1, s.count(a)
s = s.replace(a, '''_BAL_C: dict = {}


def balance(addr: str) -> float:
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
    return 0.0''')
open(p, "w").write(s)
print("patched")
