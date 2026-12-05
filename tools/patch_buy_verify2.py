import re, pathlib
p = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
s = p.read_text(encoding="utf-8")
rx = re.compile(r'    sq_used = int\(res\.get\("seqno"\) or 0\)\n.*?raise SwapError\("жетоны не пришли[^\n]*\n', re.S)
assert len(rx.findall(s)) == 1
new = '''    sq_used = int(res.get("seqno") or 0)
    if quick:
        res.update(mint=mint, out_raw=q["ask_units"], filled=0, min_out=q["min_out"])
        return res
    got = 0
    fails = 0
    applied = False
    failed = ""

    def _tx_of(h):
        for _ in range(3):
            try:
                d = ton._get("/v2/blockchain/messages/%s/transaction" % h, None, 2, 0)
                if d:
                    return d
            except Exception:
                pass
            time.sleep(0.7)
        return None

    def _check(h, sq):
        nonlocal applied, failed
        if h:
            tx = _tx_of(h)
            if tx:
                cp = (tx.get("compute_phase") or {}).get("exit_code")
                ap = (tx.get("action_phase") or {}).get("result_code")
                ab = bool((tx.get("description") or {}).get("aborted"))
                if ab or (cp not in (None, 0)) or (ap not in (None, 0)):
                    failed = "exit %s / result %s" % (cp, ap)
                else:
                    applied = True
                return
        if sq:
            for _i in range(8):
                try:
                    if ton.seqno(row["address"], fresh=True) > sq:
                        applied = True
                        return
                except Exception:
                    pass
                time.sleep(1.0)

    def _wait_tokens(rounds, first=0.4, delay=1.0):
        nonlocal got, fails
        for _i in range(rounds):
            time.sleep(first if _i < 6 else delay)
            try:
                got = token_balance(row["address"], mint) - base
                fails = 0
            except Exception:
                fails += 1
            if got <= 0:
                try:
                    _m = ton.addr_friendly(mint)
                    for _j in ton.jettons(row["address"]):
                        if ton.addr_friendly(_j["mint"]) == _m:
                            _alt = int(_j["amount"]) - base
                            if _alt > got:
                                got = _alt
                            break
                except Exception:
                    pass
            if os.environ.get("TT_DEBUG"):
                print("dbg poll %d got=%d applied=%s failed=%s" % (_i, got, applied, failed), flush=True)
            if got > 0:
                return True
        return False

    if not _wait_tokens(8):
        _check(res.get("hash") or "", sq_used)
        if not applied and not failed:
            try:
                q2 = quote_buy(mint, nano, min(2000, max(300, int(slip_bps or 500) * 2)))
            except Exception:
                q2 = None
            if q2:
                try:
                    body2 = _swap_body(row["address"], q2["min_out"], q2["ask_wallet"], fwd_gas=0)
                    payload2 = _ton_transfer_body(row["address"], nano, body2)
                    r2 = _send(phrase, row["derivation_index"], q2["pay_to"], int(q2["value"]),
                               payload2, row["version"] or "", reserve=1_000_000,
                               me=row["address"], have=have)
                    _check(r2.get("hash") or "", int(r2.get("seqno") or 0))
                    if applied and _wait_tokens(8):
                        q = q2
                except Exception:
                    pass
    if applied and got <= 0:
        _wait_tokens(10, 1.5, 1.5)
        if got <= 0:
            got = int(q["ask_units"])
    if failed and got <= 0:
        raise SwapError("жетоны не пришли, TON вернулся рефандом · " + failed)
    if got <= 0 and not applied:
        try:
            _x = ton.last_exit(row["address"])
        except Exception:
            _x = ""
        raise SwapError("жетоны не пришли, TON вернулся рефандом" + ((" · " + _x) if _x else ""))
'''
s = rx.sub(lambda m: new, s, count=1)
p.write_text(s, encoding="utf-8")
print("ok")
