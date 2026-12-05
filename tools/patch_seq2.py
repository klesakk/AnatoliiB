import re, pathlib

p = pathlib.Path("/opt/pumprdr/services/ton.py")
s = p.read_text(encoding="utf-8")
rx = re.compile(r"def seqno\(addr: str, fresh: bool = False\) -> int:.*?(?=\n\ndef last_exit)", re.S)
assert len(rx.findall(s)) == 1
new_seq = '''_SEQ_C: dict = {}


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
s = rx.sub(lambda m: new_seq, s, count=1)
p.write_text(s, encoding="utf-8")

t = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
u = t.read_text(encoding="utf-8")

a1 = "                msg = w.create_transfer_message(to_addr=to_addr, amount=int(value), seqno=sq, payload=cell)"
assert u.count(a1) == 1
u = u.replace(a1, '''                for _q in range(4):
                    if sq > 0 or have <= 0:
                        break
                    time.sleep(0.6)
                    try:
                        sq = ton.seqno(me, fresh=True)
                    except Exception:
                        pass
''' + a1)

a2 = "                ext = _V5Shim._W.raw_create_transfer_msg("
assert u.count(a2) == 1
u = u.replace(a2, '''                if sq <= 0 and not uninit:
                    for _q in range(4):
                        time.sleep(0.6)
                        try:
                            sq = ton.seqno(me, fresh=True)
                        except Exception:
                            pass
                        if sq > 0:
                            break
''' + a2)

rx3 = re.compile(r'        qid = int\(time\.time\(\) \* 1000\) & 0x7FFFFFFFFFFFFFFF\n        body = \(begin_cell\(\)\.store_uint\(CURVE_SELL.*?me=row\["address"\], have=have\)', re.S)
assert len(rx3.findall(u)) == 1
new3 = '''        qid = int(time.time() * 1000) & 0x7FFFFFFFFFFFFFFF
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
                raise SwapError("\u043a\u0440\u0438\u0432\u0430\u044f: \u0447\u0430\u0441\u0442\u044c \u043d\u0435 \u043f\u0440\u043e\u0448\u043b\u0430")
        if st != "ok":
            raise SwapError("\u043a\u0440\u0438\u0432\u0430\u044f: \u043e\u0442\u043f\u0440\u0430\u0432\u043a\u0430 \u043d\u0435 \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0434\u0438\u043b\u0430\u0441\u044c")'''
u = rx3.sub(lambda m: new3, u, count=1)
t.write_text(u, encoding="utf-8")

i = pathlib.Path("/opt/pumprdr/services/i18n.py")
w = i.read_text(encoding="utf-8")
w += ('\n_EXTRA.update({"\u0447\u0430\u0441\u0442\u044c": {"en": "part", "zh": "\u90e8\u5206", "es": "parte", "tr": "k\u0131s\u0131m"},'
      ' "\u043f\u0440\u043e\u0448\u043b\u0430": {"en": "passed", "zh": "\u901a\u8fc7", "es": "pas\u00f3", "tr": "ge\u00e7ti"},'
      ' "\u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0434\u0438\u043b\u0430\u0441\u044c": {"en": "confirmed", "zh": "\u786e\u8ba4", "es": "confirmada", "tr": "onayland\u0131"},'
      ' "\u043e\u0442\u043f\u0440\u0430\u0432\u043a\u0430": {"en": "sending", "zh": "\u53d1\u9001", "es": "env\u00edo", "tr": "g\u00f6nderim"},'
      ' "\u043a\u0440\u0438\u0432\u0430\u044f": {"en": "curve", "zh": "\u66f2\u7ebf", "es": "curva", "tr": "e\u011fri"}})\n')
i.write_text(w, encoding="utf-8")
print("ok")
