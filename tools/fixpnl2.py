import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r("    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0\n",
  "    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0\n"
  "    _pv = 0.0\n"
  "    try:\n"
  "        _pv = float(await asyncio.to_thread(Pos.current_price_ton, pos))\n"
  "    except Exception:\n"
  "        _pv = 0.0\n"
  "    _e_ton0 = (spent / tok) if tok else 0.0\n"
  "    if _pv <= 0 and worth > 0 and tok:\n"
  "        _pv = worth / tok\n"
  "    if _e_ton0 > 0 and _pv > 0:\n"
  "        pnl = (_pv / _e_ton0 - 1.0) * 100.0\n")
r('           "px_ton": ((gross / tok) if (gross > 0 and tok)\n'
  '                      else (_pt0 or ((px / usd) if (usd and px) else 0.0))),',
  '           "px_ton": _pv or _pt0 or ((px / usd) if (usd and px) else 0.0),')
p.write_text(s, encoding="utf-8")
print("ok")
