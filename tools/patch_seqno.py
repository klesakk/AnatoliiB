from pathlib import Path

p = Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
if "_seqno_fast" in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''_BD = {}''',
    '''def _seqno_fast(me: str) -> int:
    """seqno через liteserver: \u0431\u0435\u0437 HTTP, \u043b\u0438\u043c\u0438\u0442\u0435\u0440\u0430 \u0438 429."""
    try:
        st = _nums(run_get(me, "seqno", tries=1))
        if st:
            return int(st[0])
    except Exception:
        pass
    return ton.seqno(me, fresh=True)


_BD = {}''', "helper")

sub('''                    try:
                        sq = ton.seqno(me, fresh=True)
                    except Exception:
                        sq = ton.seqno(me, fresh=False)''',
    '''                    sq = _seqno_fast(me)''', "v5")

sub('''                try:
                    sq = ton.seqno(me, fresh=True)
                except Exception:
                    sq = ton.seqno(me, fresh=False)''',
    '''                sq = _seqno_fast(me)''', "v4")

p.write_text(s, encoding="utf-8")
print("ok")
