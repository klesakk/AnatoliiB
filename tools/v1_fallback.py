#!/usr/bin/env python3
"""Если pTON-кошелёк не найден — не падать, а идти обычным путём (v2)."""
import pathlib, subprocess

P = pathlib.Path("services/ton_trading.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = '''    if int(q.get("ver") or 2) == 1:
        pm = q.get("pton_master") or ""
        my_pton = jetton_wallet(row["address"], pm)
        _send('''
new = '''    pm = q.get("pton_master") or ""
    my_pton = ""
    if int(q.get("ver") or 2) == 1 and pm:
        try:
            my_pton = jetton_wallet(row["address"], pm)
        except Exception:
            my_pton = ""
    if my_pton:
        _send('''
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: откат с v1 на v2")
subprocess.run([PY, "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
