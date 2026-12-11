"""Set fulfill/reject callbacks so unused gas comes back."""
p = "/opt/pumprdr/services/ton_trading.py"
s = open(p).read()

a = '''def _dd_params():
    from pytoniq_core import begin_cell
    cb = begin_cell().store_uint(0x2E1CFA82, 32).end_cell()
    return (begin_cell().store_uint(int(time.time()) + 600, 32)
            .store_address(None).store_address(None)
            .store_maybe_ref(None).store_maybe_ref(None).end_cell())'''
assert s.count(a) == 1, ("def", s.count(a))
s = s.replace(a, '''def _dd_params(who=None):
    from pytoniq_core import begin_cell, Address
    a = Address(who) if who else None
    return (begin_cell().store_uint(int(time.time()) + 600, 32)
            .store_address(a).store_address(a)
            .store_maybe_ref(None).store_maybe_ref(None).end_cell())''')

a = "store_ref(_dd_params())"
assert s.count(a) == 2, ("call", s.count(a))
s = s.replace(a, 'store_ref(_dd_params(row["address"]))')
open(p, "w").write(s)
print("patched")
