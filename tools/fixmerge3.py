import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r("            if tchain == \"ton\":\n                _pc = c.execute(",
  "            if tchain == \"ton\":\n"
  "                _ex = c.execute(\n"
  "                    \"SELECT id, amount_raw, spent_lamports FROM positions\"\n"
  "                    \" WHERE wallet_id = ? AND mint = ? AND status = 'open'\"\n"
  "                    \" ORDER BY id DESC LIMIT 1\", (wid, mint)).fetchone()\n"
  "                _pc = c.execute(")
r("                _ep = Pos.entry_price(int(lamports), _have, _dec)\n                c.execute(",
  "                _ep = Pos.entry_price(int(lamports), _have, _dec)\n"
  "                if _ex is not None:\n"
  "                    _oid = int(_ex[\"id\"])\n"
  "                    _oa = int(_ex[\"amount_raw\"] or 0) + _have\n"
  "                    _os = int(_ex[\"spent_lamports\"] or 0) + int(lamports)\n"
  "                    c.execute(\n"
  "                        \"UPDATE positions SET amount_raw = ?, amount_start = ?, spent_lamports = ?,\"\n"
  "                        \" spent_start = ?, entry_price = ?, token_decimals = ? WHERE id = ?\",\n"
  "                        (_oa, _oa, _os, _os, Pos.entry_price(_os, _oa, _dec), _dec, _oid))\n"
  "                    c.execute(\"DELETE FROM positions WHERE id = ?\", (_pid,))\n"
  "                    c.commit()\n"
  "                    return \"ton:\" + (r.get(\"hash\") or r[\"wallet\"]), int(r[\"out_raw\"]), _oid\n"
  "                c.execute(")
r('''                        c.execute(
                            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                            " spent_lamports, spent_start, status) VALUES (?,?,?,?,?,?,'open')",
                            (o["wallet_id"], o["mint"], int(_r.get("filled") or _r["out_raw"]),
                             int(_r.get("filled") or _r["out_raw"]), int(o["lamports"] or 0),
                             int(o["lamports"] or 0)))
                        c.commit()
''',
'''                        _og = int(_r.get("filled") or _r["out_raw"])
                        if Pos.merge_open(c, o["wallet_id"], o["mint"], _og,
                                          int(o["lamports"] or 0)) is None:
                            c.execute(
                                "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                                " spent_lamports, spent_start, status) VALUES (?,?,?,?,?,?,'open')",
                                (o["wallet_id"], o["mint"], _og, _og, int(o["lamports"] or 0),
                                 int(o["lamports"] or 0)))
                        c.commit()
''')
p.write_text(s, encoding="utf-8")
print("ok")
