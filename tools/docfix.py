#!/usr/bin/env python3
import pathlib, subprocess

D = pathlib.Path("tools/dedupe.py")
P = pathlib.Path("services/positions.py")
d = D.read_text(encoding="utf-8")
p = P.read_text(encoding="utf-8")

DOC = '"""Merge duplicate open positions for the same wallet and mint.\n\nRun with PYTHONPATH=. :  PYTHONPATH=. ./.venv/bin/python tools/dedupe.py\n"""\n\n'
if not d.startswith('"""'):
    D.write_text(DOC + d, encoding="utf-8")
    print("dedupe: докстринг")
else:
    print("dedupe: уже есть")

old = "def merge_open(conn, wallet_id: int, mint: str, add_raw: int, add_spent: int, dec=None):\n"
new = old + ('    """Add a new buy into the latest open position for the same wallet and mint.\n\n'
             '    Returns the merged position id, or None when no open position exists.\n    """\n')
if '"""Add a new buy' not in p:
    assert p.count(old) == 1, "якорь merge_open: count=%d" % p.count(old)
    P.write_text(p.replace(old, new, 1), encoding="utf-8")
    print("merge_open: докстринг")
else:
    print("merge_open: уже есть")

for f in ("tools/dedupe.py", "services/positions.py"):
    subprocess.run(["./.venv/bin/python", "-m", "py_compile", f], check=True)
print("py_compile ok")
