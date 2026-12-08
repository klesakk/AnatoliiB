#!/usr/bin/env python3
"""История: нулевой pnl_lamports — это «нет данных», а не 0.0%."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = '''    win = loss = 0
    for r in rows:
        spent = int(r["spent_lamports"] or 0)
        pnl = (int(r["pnl_lamports"] or 0) / spent * 100) if spent else 0.0
        if pnl >= 0:
            win += 1
        else:
            loss += 1
        lines.append(f"#{r['id']} <code>{short(r['mint'], 5)}</code> · "
                     f"{sol_str(spent / LAMPORTS)} {unit_of(r['ch'] or 'sol')} · <b>{pnl:+.1f}%</b>")
    if rows:
        lines += [DIV, f"плюс: <b>{win}</b> · минус: <b>{loss}</b>"]'''
new = '''    win = loss = unk = 0
    for r in rows:
        spent = int(r["spent_lamports"] or 0)
        _p = r["pnl_lamports"]
        if not spent or _p is None or int(_p) == 0:
            unk += 1
            _t = "—"
        else:
            _pn = int(_p) / spent * 100
            if _pn >= 0:
                win += 1
            else:
                loss += 1
            _t = "%+.1f%%" % _pn
        lines.append(f"#{r['id']} <code>{short(r['mint'], 5)}</code> · "
                     f"{sol_str(spent / LAMPORTS)} {unit_of(r['ch'] or 'sol')} · <b>{_t}</b>")
    if rows:
        lines += [DIV, f"плюс: <b>{win}</b> · минус: <b>{loss}</b>"
                  + (f" · без данных: <b>{unk}</b>" if unk else "")]'''
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: честная история")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
