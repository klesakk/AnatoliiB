import pathlib

T = pathlib.Path("services/ton_trading.py")
s = T.read_text(encoding="utf-8")

old = '''            code = getattr(r, "exit_code", None)
            if code is None and isinstance(r, tuple):
                code, r = r[0], r[1]
            return int(code), r'''
assert s.count(old) == 1, "run_get tail"
s = s.replace(old, '''            if isinstance(r, tuple):
                r = r[-1] if not isinstance(r[0], int) else r[1]
            return list(r or [])''')

old = '''    code, stack = run_get(mint, "get_bonding_data")
    if code != 0:
        raise SwapError("get_bonding_data exit %d" % code)
    d = _nums(stack)'''
assert s.count(old) == 1, "bonding_data tail"
s = s.replace(old, '''    d = _nums(run_get(mint, "get_bonding_data"))''')

T.write_text(s, encoding="utf-8")
print("patched")
