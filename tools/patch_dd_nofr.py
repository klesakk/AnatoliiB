p = "services/ton_trading.py"
s = open(p).read()
old = "            .store_maybe_ref(cb).store_maybe_ref(cb).end_cell())"
assert s.count(old) == 1
s = s.replace(old, "            .store_maybe_ref(None).store_maybe_ref(None).end_cell())")
open(p, "w").write(s)
print("patched")
