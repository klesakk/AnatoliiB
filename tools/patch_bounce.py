import pathlib
p = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
s = p.read_text(encoding="utf-8")

a0 = 'def _send_v5(phrase, to_addr, value, payload, tk=False, reserve=TON_RESERVE, have=None):'
assert s.count(a0) == 1
s = s.replace(a0, 'def _send_v5(phrase, to_addr, value, payload, tk=False, reserve=TON_RESERVE, have=None,\n              bounce=True):')

a1 = '''             .store_uint(0, 2).store_address(PAddress(to_addr)).store_coins(int(value))
             .store_uint(0, 1).store_coins(0)'''
assert s.count(a1) == 1
s = s.replace(a1, '''             .store_uint(0, 2).store_address(PAddress(to_addr)).store_coins(int(value))
             .store_uint(1 if bounce else 0, 1).store_coins(0)''')

a2 = 'def _send(phrase, index, to_addr, value, payload, version="v4r2", reserve=TON_RESERVE,\n          me="", have=0):'
assert s.count(a2) == 1
s = s.replace(a2, 'def _send(phrase, index, to_addr, value, payload, version="v4r2", reserve=TON_RESERVE,\n          me="", have=0, bounce=True):')

a3 = '        return _send_v5(phrase, to_addr, value, payload, tk=(version == "v5tk"), reserve=reserve, have=have)'
assert s.count(a3) == 1
s = s.replace(a3, '        return _send_v5(phrase, to_addr, value, payload, tk=(version == "v5tk"),\n                        reserve=reserve, have=have, bounce=bounce)')

a4 = 'msg = w.create_transfer_message(to_addr=to_addr, amount=int(value), seqno=sq, payload=cell)'
assert s.count(a4) == 1
s = s.replace(a4, 'msg = w.create_transfer_message(to_addr=to_addr, amount=int(value), seqno=sq,\n                                         payload=cell, bounce=bounce)')

a5 = '''    to = ton.raw(ton.addr_friendly(to))
    st = None'''
assert s.count(a5) == 1
s = s.replace(a5, '''    to = ton.raw(ton.addr_friendly(to))
    bounce = True
    try:
        _acc = ton._get("/v2/accounts/%s" % to, None, 2, 0) or {}
        if (_acc.get("status") or "") in ("uninit", "nonexist", "non-existing"):
            bounce = False
    except Exception:
        pass
    st = None''')

a6 = '        r = _send(phrase, row["derivation_index"], to, nano, None, row["version"] or "")'
assert s.count(a6) == 1
s = s.replace(a6, '        r = _send(phrase, row["derivation_index"], to, nano, None, row["version"] or "",\n                  bounce=bounce)')
p.write_text(s, encoding="utf-8")
print("ok")
