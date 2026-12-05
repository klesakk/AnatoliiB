import pathlib

p = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
s = p.read_text(encoding="utf-8")

anchor = "def buy_curve(conn, cfg, wallet_id, mint, nano, slip_bps=0, quick=False):"
helper = '''def _msg_ok(h, tries=3):
    """ok / fail / None: состояние транзакции по хешу сообщения."""
    for _ in range(tries):
        try:
            d = ton._get("/v2/blockchain/messages/%s/transaction" % h, None, 2, 0)
        except Exception:
            d = None
        if d:
            cp = (d.get("compute_phase") or {}).get("exit_code")
            ap = (d.get("action_phase") or {}).get("result_code")
            ab = bool((d.get("description") or {}).get("aborted"))
            if ab or (cp not in (None, 0)) or (ap not in (None, 0)):
                return "fail"
            return "ok"
        time.sleep(0.7)
    return None


'''
assert s.count(anchor) == 1
s = s.replace(anchor, helper + anchor)

old = '''    h = ""
    got = 0
    for _att in range(2):
        body = (begin_cell().store_uint(CURVE_BUY, 32).store_uint(qid, 64)
                .store_coins(int(nano)).store_coins(int(min_out)).end_cell())
        h = _send(phrase, row["derivation_index"], to, value, body,
                  row["version"] or "", reserve=1_000_000, me=row["address"], have=have)
        for _j in range(8):
            time.sleep(0.3 if _j < 4 else 0.7)
            try:
                got = token_balance(row["address"], mint) - base
            except Exception:
                continue
            if got > 0:
                break
        if got > 0:
            break
        if _att == 0:
            for _ in range(3):
                time.sleep(1.5)
                try:
                    got = token_balance(row["address"], mint) - base
                except Exception:
                    pass
                if got > 0:
                    break
            if got > 0:
                break
            min_out = max(1, min_out // 2)
            print("curve retry", mint, min_out)
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}'''
new = '''    h = ""
    got = 0
    state = None
    for _att in range(2):
        body = (begin_cell().store_uint(CURVE_BUY, 32).store_uint(qid, 64)
                .store_coins(int(nano)).store_coins(int(min_out)).end_cell())
        r = _send(phrase, row["derivation_index"], to, value, body,
                  row["version"] or "", reserve=1_000_000, me=row["address"], have=have)
        h = r.get("hash") or ""
        sq = int(r.get("seqno") or 0)
        for _j in range(8):
            time.sleep(0.3 if _j < 4 else 0.7)
            try:
                got = token_balance(row["address"], mint) - base
            except Exception:
                got = 0
            if got > 0:
                break
        if got > 0:
            break
        state = _msg_ok(h) if h else None
        if state is None and sq:
            for _ in range(8):
                try:
                    if ton.seqno(row["address"], fresh=True) > sq:
                        state = "ok"
                        break
                except Exception:
                    pass
                time.sleep(1.0)
        if state == "fail":
            break
        if state is None:
            min_out = max(1, min_out // 2)
            print("curve retry", mint, min_out)
            continue
        for _ in range(10):
            time.sleep(1.5)
            try:
                got = token_balance(row["address"], mint) - base
            except Exception:
                got = 0
            if got > 0:
                break
        break
    return {"hash": h, "wallet": row["address"], "filled": got, "out_raw": got}'''
assert s.count(old) == 1
s = s.replace(old, new)
p.write_text(s, encoding="utf-8")

t = pathlib.Path("/opt/pumprdr/tools/ton_live.py")
u = t.read_text(encoding="utf-8")
a2 = '    elif cmd == "sell":\n'
n2 = '''    elif cmd == "buycurve":
        nano = int(round(float(sys.argv[4]) * NANO))
        t0 = time.time()
        try:
            r = TT.buy_curve(c, cfg, wid, mint, nano, 0)
            print("OK %.1fs %s" % (time.time() - t0, r))
        except Exception:
            print("FAIL %.1fs" % (time.time() - t0))
            traceback.print_exc()
    elif cmd == "sell":
'''
assert u.count(a2) == 1
t.write_text(u.replace(a2, n2), encoding="utf-8")
print("ok")
