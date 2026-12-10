p = "services/ton_trading.py"
s = open(p).read()

old = '''def _dd_in(addr: str, t0: int) -> int:'''
assert s.count(old) == 1
s = s.replace(old, '''def _dd_op(im) -> int:
    v = (im or {}).get("op_code")
    if v is None:
        return -1
    try:
        return int(v, 16) if isinstance(v, str) else int(v)
    except Exception:
        return -1


def _dd_in(addr: str, t0: int) -> int:''')

old = '        if im.get("op_code") in (0xD53276DB, 0xFFFFFFFF, None):'
assert s.count(old) == 2, s.count(old)
s = s.replace(old, '        if _dd_op(im) in (0xD53276DB, 0xFFFFFFFF, -1):')

old = '        if im.get("op_code") == 0xD53276DB:'
assert s.count(old) == 1
s = s.replace(old, '        if _dd_op(im) == 0xD53276DB:')
open(p, "w").write(s)
print("patched")
