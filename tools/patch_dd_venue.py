p = "services/ton_trading.py"
s = open(p).read()
old = '''    v = ""
    ops = _ops_of(mint)
'''
assert s.count(old) == 1
new = '''    try:
        if dedust_pool(mint):
            if len(_VENUE) > 500:
                _VENUE.clear()
            _VENUE[mint] = (time.time(), "dedust")
            return "dedust"
    except Exception:
        pass
    v = ""
    ops = _ops_of(mint)
'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
