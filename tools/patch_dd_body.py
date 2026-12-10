import re

p = "services/ton_trading.py"
s = open(p).read()

s, n = re.subn(r"OP_VAULT_NATIVE\s*=\s*0x[0-9a-fA-F]+",
               "OP_VAULT_NATIVE = 0x6F979EF5", s)
assert n == 1, ("opcode", n)

old = '''    body = (begin_cell().store_uint(OP_VAULT_NATIVE, 32).store_uint(qid, 64)
            .store_coins(nano).store_address(Address(pool)).store_uint(0, 1)
            .store_coins(limit).store_maybe_ref(None)
            .store_ref(_dd_params()).end_cell())'''
assert s.count(old) == 1, s.count(old)

new = '''    sp = (begin_cell().store_uint(int(time.time()) + 600, 32)
          .store_address(Address(row["address"])).store_uint(0, 2)
          .store_uint(0, 1).store_uint(0, 1))
    stp = begin_cell().store_uint(0, 1).store_coins(limit).store_uint(0, 1)
    st = begin_cell().store_address(Address(pool)).store_ref(stp.end_cell())
    body = (begin_cell().store_uint(OP_VAULT_NATIVE, 32).store_uint(qid, 64)
            .store_coins(nano).store_ref(st.end_cell())
            .store_ref(sp.end_cell()).end_cell())'''
s = s.replace(old, new)

s = s.replace("Buy on DeDust through the native vault (op 0xea06185d).",
              "Buy on DeDust through the native vault (op 0x6f979ef5).")
open(p, "w").write(s)
print("patched")
