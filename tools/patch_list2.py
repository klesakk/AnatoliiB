from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")
if "cur_ton = Pos.current_price_ton(p)" in s:
    print("already")
    raise SystemExit(0)


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''            try:
                cur = 0.0
                try:
                    snap = TI.snapshot(p["mint"])
                    cur = snap.get("price") or 0
                except Exception:
                    cur = 0.0
                if not cur:
                    try:
                        _pt = Pos.current_price_ton(p)
                    except Exception:
                        _pt = 0.0
                    if _pt > 0 and _usd:
                        cur = _pt * _usd
                ent = float(p["entry_price"] or 0)
                if not ent:
                    ent = Pos.entry_price(p["spent_lamports"], p["amount_raw"],
                                          p["token_decimals"] or 9) or 0
                cur_ton = (cur / _usd) if _usd else 0
                if cur_ton and ent:''',
    '''            try:
                cur_ton = 0.0
                try:
                    cur_ton = Pos.current_price_ton(p)
                except Exception:
                    cur_ton = 0.0
                if not cur_ton and _usd:
                    try:
                        cur = TI.snapshot(p["mint"]).get("price") or 0
                    except Exception:
                        cur = 0.0
                    cur_ton = (cur / _usd) if cur else 0.0
                ent = float(p["entry_price"] or 0)
                if not ent:
                    ent = Pos.entry_price(p["spent_lamports"], p["amount_raw"],
                                          p["token_decimals"] or 9) or 0
                if cur_ton and ent:''', "list price")

sub('''                for r in rows:
                    try:
                        pnl = await asyncio.to_thread(Pos.pnl_pct, rpc, r)''',
    '''                for r in rows:
                    if r.get("chain") == "ton":
                        continue
                    try:
                        pnl = await asyncio.to_thread(Pos.pnl_pct, rpc, r)''', "monitor skip")

p.write_text(s, encoding="utf-8")
print("ok")
