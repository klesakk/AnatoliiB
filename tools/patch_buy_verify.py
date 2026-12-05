import re, pathlib
p = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
s = p.read_text(encoding="utf-8")
rx = re.compile(r'    sq_used = int\(res\.get\("seqno"\) or 0\)\n.*?raise SwapError\("жетоны не пришли[^\n]*\n', re.S)
assert len(rx.findall(s)) == 1
new = '''    sq_used = int(res.get("seqno") or 0)
    if quick:
        res.update(mint=mint, out_raw=q["ask_units"], filled=0, min_out=q["min_out"])
        return res
    applied = bool(res.get("hash"))
    got = 0
    fails = 0

    def _wait_tokens(rounds, first=0.4, delay=1.0):
        nonlocal got, fails
        for _i in range(rounds):
            time.sleep(first if _i < 6 else delay)
            try:
                got = token_balance(row["address"], mint) - base
                fails = 0
            except Exception:
                fails += 1
            if os.environ.get("TT_DEBUG"):
                print("dbg poll %d got=%d applied=%s" % (_i, got, applied), flush=True)
            if got > 0:
                return True
        return False

    if not _wait_tokens(20):
        if sq_used:
            for _i in range(10):
                try:
                    if ton.seqno(row["address"], fresh=True) > sq_used:
                        applied = True
                        break
                except Exception:
                    pass
                time.sleep(1.0)
        if not applied:
            try:
                q2 = quote_buy(mint, nano, min(2000, max(300, int(slip_bps or 500) * 2)))
            except Exception:
                q2 = None
            if q2:
                try:
                    body2 = _swap_body(row["address"], q2["min_out"], q2["ask_wallet"], fwd_gas=0)
                    payload2 = _ton_transfer_body(row["address"], nano, body2)
                    _send(phrase, row["derivation_index"], q2["pay_to"], int(q2["value"]),
                          payload2, row["version"] or "", reserve=1_000_000,
                          me=row["address"], have=have)
                    applied = True
                    if _wait_tokens(10):
                        q = q2
                except Exception:
                    pass
    if got <= 0 and applied:
        _wait_tokens(8, 1.5, 1.5)
        if got <= 0:
            got = int(q["ask_units"])
    if got <= 0:
        try:
            _x = ton.last_exit(row["address"])
        except Exception:
            _x = ""
        raise SwapError("жетоны не пришли, TON вернулся рефандом" + ((" · " + _x) if _x else ""))
'''
s = rx.sub(lambda m: new, s, count=1)
p.write_text(s, encoding="utf-8")
print("ok")
