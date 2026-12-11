#!/usr/bin/env python3
"""PnL: убрать удвоение на закрытии и фантомный плюс на свежей позиции."""
p = "tg.py"
s = open(p, encoding="utf-8").read()

if "_fresh = _age < 120" in s:
    print("already patched")
    raise SystemExit(0)

OLD1 = '''            _left = 0 if pct >= 100 else _now
            _pn = int(row[3] or 0) + int(out * LAMPORTS) - sold_part'''
NEW1 = '''            _left = 0 if pct >= 100 else _now
            # при 100% pnl_lamports уже посчитан как выплата - вход
            if pct >= 100:
                _pn = int(row[3] or 0)
            else:
                _pn = int(row[3] or 0) + int(out * LAMPORTS) - sold_part'''
assert s.count(OLD1) == 1, "anchor _pn: %d" % s.count(OLD1)
s = s.replace(OLD1, NEW1)

OLD2 = '''    _e_ton0 = (_ss / _as) if (_ss > 0 and _as > 0) else ((spent / tok) if tok else 0.0)'''
NEW2 = '''    _e_ton0 = (_ss / _as) if (_ss > 0 and _as > 0) else ((spent / tok) if tok else 0.0)
    # первые 120 с цена входа маргинальная: внешний источник цены даёт
    # фантомный плюс на только что открытой позиции
    _age = 1e9
    try:
        _ac = _conn()
        _age = float(_ac.execute(
            "SELECT (julianday('now') - julianday(?)) * 86400 FROM positions WHERE id = ?",
            (pos["opened_at"], pid)).fetchone()[0] or 0.0)
        _ac.close()
    except Exception:
        _age = 1e9
    _fresh = _age < 120
    if _fresh and _e_ton0 > 0:
        _pv = _e_ton0'''
assert s.count(OLD2) == 1, "anchor _e_ton0: %d" % s.count(OLD2)
s = s.replace(OLD2, NEW2)

OLD3 = '''    if _e_ton0 > 0 and _pv > 0:
        pnl = (_pv / _e_ton0 - 1.0) * 100.0'''
NEW3 = '''    if _e_ton0 > 0 and _pv > 0:
        pnl = (_pv / _e_ton0 - 1.0) * 100.0
    if (not _fresh) and gross > 0 and tok > 0 and _pv > 0:
        _pg = gross / tok
        if _pg > 0 and (_pv / _pg > 1.6 or _pg / _pv > 1.6):
            _pv = _pg
            if _e_ton0 > 0:
                pnl = (_pv / _e_ton0 - 1.0) * 100.0'''
assert s.count(OLD3) == 1, "anchor pnl: %d" % s.count(OLD3)
s = s.replace(OLD3, NEW3)

open(p, "w", encoding="utf-8").write(s)
print("patched: pnl double count, fresh entry, price-source clamp")
