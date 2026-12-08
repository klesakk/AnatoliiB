#!/usr/bin/env python3
"""Продажа и лимитка: записывать pnl_lamports при закрытии."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

def sub(old, new, tag):
    global src
    if new in src:
        print("уже есть:", tag); return
    n = src.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new, 1)
    print("вставлено:", tag)

sub('''                if pct >= 100:
                    c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now'),"
                              " amount_raw = '0' WHERE id = ? AND status = 'open'", (pid,))''',
'''                if pct >= 100:
                    c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now'),"
                              " amount_raw = '0', pnl_lamports = ? - COALESCE(spent_lamports, 0)"
                              " WHERE id = ? AND status = 'open'",
                              (int(r.get("out_raw") or 0), pid))''',
"продажа")

sub('''                            c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now')"
                                      " WHERE wallet_id = ? AND mint = ? AND status = 'open'",
                                      (o["wallet_id"], o["mint"]))''',
'''                            c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now'),"
                                      " amount_raw = '0', pnl_lamports = ? - COALESCE(spent_lamports, 0)"
                                      " WHERE wallet_id = ? AND mint = ? AND status = 'open'",
                                      (int(_r.get("out_raw") or 0), o["wallet_id"], o["mint"]))''',
"лимитка")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
