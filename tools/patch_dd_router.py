p = "services/ton_trading.py"
s = open(p).read()

old = "OP_VAULT_NATIVE = 0x6F979EF5"
assert s.count(old) == 1
s = s.replace(old, "OP_VAULT_NATIVE = 0xEA06185D")

old = 'DEDUST_VAULT_TON = "0:A62E788FB042F86DF044EB1205E0FC7695C227A164B65895B834F1EB29DE570B"'
assert s.count(old) == 1
s = s.replace(old, old + '\nDEDUST_ROUTER = "0:DAE153A74D894BBC32748198CD626E4F5DF4A69AD2FA56CE80FC2644B5708D20"')

old = "DD_GAS = 50_000_000"
assert s.count(old) == 1
s = s.replace(old, "DD_GAS = 120_000_000")

old = '''    keep = 10000 - _dd_fee(pool)
    s_t = 10 ** (18 - 9)
    s_j = 10 ** (18 - _dd_dec(mint))
    r_t = rt * s_t
    r_j = rj * s_j
    amt = int(amount) * (s_j if in_mint else s_t)'''
assert s.count(old) == 1
new = '''    keep = 10000 - _dd_fee(pool)
    r_t = rt
    r_j = rj
    amt = int(amount)'''
s = s.replace(old, new)
s = s.replace('"""Output in 18-dec scale from pool reserves; V2 has no estimate getter."""',
              '"""Output in raw pool units from reserves; V2 has no estimate getter."""')

old = '''    return (begin_cell().store_uint(int(time.time()) + 600, 32)
            .store_address(None).store_address(None)
            .store_maybe_ref(None).store_maybe_ref(None).end_cell())'''
assert s.count(old) == 1
new = '''    cb = begin_cell().store_uint(0x2E1CFA82, 32).end_cell()
    return (begin_cell().store_uint(int(time.time()) + 600, 32)
            .store_address(None).store_address(None)
            .store_maybe_ref(cb).store_maybe_ref(cb).end_cell())'''
s = s.replace(old, new)

old = '''    sp = (begin_cell().store_uint(int(time.time()) + 600, 32)
          .store_address(Address(row["address"])).store_uint(0, 2)
          .store_uint(0, 1).store_uint(0, 1))
    stp = begin_cell().store_uint(0, 1).store_coins(limit).store_uint(0, 1)
    st = begin_cell().store_address(Address(pool)).store_ref(stp.end_cell())
    body = (begin_cell().store_uint(OP_VAULT_NATIVE, 32).store_uint(qid, 64)
            .store_coins(nano).store_ref(st.end_cell())
            .store_ref(sp.end_cell()).end_cell())'''
assert s.count(old) == 1
new = '''    body = (begin_cell().store_uint(OP_VAULT_NATIVE, 32).store_uint(qid, 64)
            .store_coins(nano).store_address(Address(pool)).store_uint(0, 1)
            .store_coins(limit).store_maybe_ref(None)
            .store_ref(_dd_params()).end_cell())'''
s = s.replace(old, new)

old = "ton.addr_friendly(DEDUST_VAULT_TON),\n              value, body"
assert s.count(old) == 1
s = s.replace(old, "ton.addr_friendly(DEDUST_ROUTER),\n              value, body")

s = s.replace("Buy on DeDust through the native vault (op 0x6f979ef5).",
              "Buy on DeDust through the router (op 0xea06185d).")
open(p, "w").write(s)
print("patched")
