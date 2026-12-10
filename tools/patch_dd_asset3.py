p = "services/ton_trading.py"
s = open(p).read()
old = '    return (begin_cell().store_uint(1, 4).store_int(a.wc, 8)'
assert s.count(old) == 1
s = s.replace(old, '    return (begin_cell().store_uint(1, 2).store_int(a.wc, 8)')
open(p, "w").write(s)
print("patched")
