import pathlib
p = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
s = p.read_text(encoding="utf-8")

a1 = '''             .store_uint(0, 2).store_address(PAddress(to_addr)).store_coins(int(value))
             .store_uint(1 if bounce else 0, 1).store_coins(0)'''
assert s.count(a1) == 1
s = s.replace(a1, '''             .store_uint(0, 2).store_address(PAddress(to_addr)).store_coins(int(value))
             .store_uint(0, 1).store_coins(0)''')

a2 = '    inner = (begin_cell().store_uint(0, 1).store_uint(1, 1).store_uint(1, 1).store_uint(0, 1)'
assert s.count(a2) == 1
s = s.replace(a2, '    inner = (begin_cell().store_uint(0, 1).store_uint(1, 1)\\n'
                  '             .store_uint(1 if bounce else 0, 1).store_uint(0, 1)')
p.write_text(s, encoding="utf-8")
print("ok")
