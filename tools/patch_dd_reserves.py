#!/usr/bin/env python3
"""Stack items are Slice objects whose .value is a string: parse the item itself."""
import pathlib, subprocess

p = pathlib.Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")

OLD = '''def _dd_reserves(pool: str):
    """(ton, jetton) reserves in 18-dec scale; TON side is detected, not assumed."""
    st = run_get_args(pool, "get_assets", [])
    sides = []
    for it in st:
        c = getattr(it, "value", it)
        try:
            sides.append(c.begin_parse().load_uint(4))
        except Exception:
            sides.append(-1)
    r = _nums(run_get_args(pool, "get_reserves", []))
    if len(r) < 2 or sorted(sides) != [0, 1]:
        raise SwapError("dedust: резервы не читаются")
    return (r[0], r[1]) if sides[0] == 0 else (r[1], r[0])'''

NEW = '''def _dd_obj(it):
    """Stack item as a parseable object: .value is sometimes the string '<none>'."""
    v = getattr(it, "value", it)
    if isinstance(v, (int, str)) or v is None:
        return it
    return v


def _dd_side(it) -> int:
    v = _dd_obj(it)
    try:
        return v.load_uint(4) if hasattr(v, "load_uint") else v.begin_parse().load_uint(4)
    except Exception:
        return -1


def _dd_reserves(pool: str):
    """(ton, jetton) reserves; the TON side is detected, not assumed."""
    st = run_get_args(pool, "get_assets", [])
    sides = [_dd_side(it) for it in st]
    r = _nums(run_get_args(pool, "get_reserves", []))
    if len(r) < 2 or sorted(sides) != [0, 1]:
        raise SwapError("dedust: резервы не читаются (%s / %s)" % (sides, len(r)))
    return (r[0], r[1]) if sides[0] == 0 else (r[1], r[0])'''

assert s.count(OLD) == 1, s.count(OLD)
s = s.replace(OLD, NEW, 1)

OLD2 = '''def _dd_addr(stack) -> str:
    for it in stack or []:
        v = getattr(it, "value", it)
        try:
            return ton.addr_friendly(str(v))
        except Exception:
            continue
    return ""'''
NEW2 = '''def _dd_addr(stack) -> str:
    for it in stack or []:
        try:
            return ton.addr_friendly(str(_dd_obj(it)))
        except Exception:
            continue
    return ""'''
assert s.count(OLD2) == 1, s.count(OLD2)
s = s.replace(OLD2, NEW2, 1)

p.write_text(s, encoding="utf-8")
subprocess.run(["./.venv/bin/python", "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
