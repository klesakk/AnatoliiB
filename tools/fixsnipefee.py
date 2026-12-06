import json

E = "services/engines.py"
T = "services/ton_trading.py"
I = "services/i18n.py"
e = open(E, encoding="utf-8").read()
t = open(T, encoding="utf-8").read()


def one(buf, a, b, n=1):
    assert buf.count(a) == n, (buf.count(a), a[:60])
    return buf.replace(a, b)


e = one(e, "                            if _amt < 1_000_000:\n                                continue",
        "                            if _amt < 500_000_000:\n                                continue")

e = one(e, '    out.append(DIVS)\n    if sig:',
        '    out.append(DIVS)\n'
        '    if tag in ("\u0441\u043d\u0430\u0439\u043f", "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440"):\n'
        '        out.append("<i>\u043a\u0440\u0438\u0432\u0430\u044f \u0431\u0435\u0440\u0451\u0442 0.1 TON '
        '\u043d\u0430 \u0432\u0445\u043e\u0434 \u00b7 \u043d\u0430\u043b\u043e\u0433 10% '
        '\u043d\u0430 \u0432\u044b\u0445\u043e\u0434</i>")\n'
        '    if sig:')

t = one(t, '        body = _swap_body(row["address"], q["min_out"], q["ask_wallet"],\n'
           '                          referral=REFERRAL, ref_fee=int(FEE_BPS or 0), fwd_gas=q.get("fwd") or 0)',
        '        _src = ""\n'
        '        try:\n'
        '            _pr = conn.execute(\n'
        '                "SELECT source FROM positions WHERE wallet_id = ? AND mint = ?"\n'
        '                " AND status = \'open\' ORDER BY id DESC LIMIT 1",\n'
        '                (wallet_id, mint)).fetchone()\n'
        '            _src = ((_pr["source"] if _pr else "") or "")\n'
        '        except Exception:\n'
        '            _src = ""\n'
        '        _rf = 0 if _src in ("\u0441\u043d\u0430\u0439\u043f", "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440") '
        'else int(FEE_BPS or 0)\n'
        '        body = _swap_body(row["address"], q["min_out"], q["ask_wallet"],\n'
        '                          referral=REFERRAL, ref_fee=_rf, fwd_gas=q.get("fwd") or 0)')

open(E, "w", encoding="utf-8").write(e)
open(T, "w", encoding="utf-8").write(t)

with open(I, "a", encoding="utf-8") as fh:
    fh.write("\n\n_EXTRA.update({\n"
             "    \"\u043a\u0440\u0438\u0432\u0430\u044f\": \"curve\",\n"
             "    \"\u0431\u0435\u0440\u0451\u0442\": \"takes\",\n"
             "})\n")

p = "data/snipe.json"
d = json.load(open(p))
for v in d.values():
    v["amount"] = 500_000_000
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print(d)

import py_compile
py_compile.compile(E, doraise=True)
py_compile.compile(T, doraise=True)
py_compile.compile(I, doraise=True)
print("oksnipefee")
