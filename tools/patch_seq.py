import pathlib

p = pathlib.Path("/opt/pumprdr/services/ton.py")
s = p.read_text(encoding="utf-8")
old = '''def seqno(addr: str, fresh: bool = False) -> int:
    d = None if fresh else _get(f"/v2/wallets/{raw(addr)}", ttl=5)
    if d and "seqno" in d:
        return int(d["seqno"])
    try:
        r = requests.post(BASE + f"/v2/blockchain/accounts/{raw(addr)}/methods/seqno",
                          headers=_hdr(), json={"args": []}, timeout=15)
        if r.status_code == 200:
            st = (r.json() or {}).get("stack") or []
            if st and st[0].get("type") == "num":
                return int(st[0]["num"], 16)
    except Exception:
        pass
    return 0'''
new = '''_SEQ_C: dict = {}


def seqno(addr: str, fresh: bool = False) -> int:
    k = raw(addr)
    d = None if fresh else _get(f"/v2/wallets/{k}", ttl=5)
    if d and "seqno" in d:
        _SEQ_C[k] = int(d["seqno"])
        return int(d["seqno"])
    for _i in range(2):
        try:
            r = requests.post(BASE + f"/v2/blockchain/accounts/{k}/methods/seqno",
                              headers=_hdr(), json={"args": []}, timeout=15)
            if r.status_code == 200:
                st = (r.json() or {}).get("stack") or []
                if st and st[0].get("type") == "num":
                    v = int(st[0]["num"], 16)
                    _SEQ_C[k] = v
                    return v
        except Exception:
            pass
        time.sleep(0.5)
    return _SEQ_C.get(k, 0)'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")

t = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
u = t.read_text(encoding="utf-8")

a1 = '''                try:
                    sq = ton.seqno(me, fresh=True)
                except Exception:
                    sq = ton.seqno(me, fresh=False)
                msg = w.create_transfer_message(to_addr=to_addr, amount=int(value), seqno=sq, payload=cell)'''
n1 = '''                try:
                    sq = ton.seqno(me, fresh=True)
                except Exception:
                    sq = ton.seqno(me, fresh=False)
                for _q in range(4):
                    if sq > 0 or have <= 0:
                        break
                    time.sleep(0.6)
                    try:
                        sq = ton.seqno(me, fresh=True)
                    except Exception:
                        pass
                msg = w.create_transfer_message(to_addr=to_addr, amount=int(value), seqno=sq, payload=cell)'''
assert u.count(a1) == 1
u = u.replace(a1, n1)

a2 = '''                    try:
                        sq = ton.seqno(me, fresh=True)
                    except Exception:
                        sq = ton.seqno(me, fresh=False)
                ext = _V5Shim'''
n2 = '''                    try:
                        sq = ton.seqno(me, fresh=True)
                    except Exception:
                        sq = ton.seqno(me, fresh=False)
                    if sq <= 0 and not uninit:
                        for _q in range(4):
                            time.sleep(0.6)
                            try:
                                sq = ton.seqno(me, fresh=True)
                            except Exception:
                                pass
                            if sq > 0:
                                break
                ext = _V5Shim'''
assert u.count(a2) == 1
u = u.replace(a2, n2)

a3 = '''        qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
        body = (begin_cell().store_uint(CURVE_SELL, 32).store_uint(qid, 64)
                .store_coins(left).store_address(Address(row["address"]))
                .store_coins(int(q["min_out"])).end_cell())
        last = _send(phrase, row["derivation_index"], jw, int(q["value"]), body,
                     row["version"] or "", reserve=1_000_000,
                     me=row["address"], have=have)'''
n3 = '''        qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
        st = None
        for _try in range(2):
            body = (begin_cell().store_uint(CURVE_SELL, 32).store_uint(qid, 64)
                    .store_coins(left).store_address(Address(row["address"]))
                    .store_coins(int(q["min_out"])).end_cell())
            rr = _send(phrase, row["derivation_index"], jw, int(q["value"]), body,
                       row["version"] or "", reserve=1_000_000,
                       me=row["address"], have=have)
            _hh = rr.get("hash") or ""
            if isinstance(_hh, dict):
                _hh = _hh.get("hash") or ""
            st = _msg_ok(_hh) if _hh else None
            if st is None:
                _sq = int(rr.get("seqno") or 0)
                for _i in range(8):
                    try:
                        if _sq and ton.seqno(row["address"], fresh=True) > _sq:
                            st = "ok"
                            break
                    except Exception:
                        pass
                    time.sleep(1.0)
            if st == "ok":
                last = rr
                break
            if st == "fail":
                raise SwapError("�кривая: часть не прошла")
        if st != "ok":
            raise SwapError("кривая: отправка не подтвердилась")'''
assert u.count(a3) == 1
u = u.replace(a3, n3)
t.write_text(u, encoding="utf-8")
print("ok")
