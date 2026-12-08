#!/usr/bin/env python3
"""_limits: TTL-кэш 60 с, сброс при изменении лимита."""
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

sub('''def _limits(c, client_id: int) -> dict:
    row = c.execute("SELECT * FROM limits WHERE client_id = ?", (client_id,)).fetchone()''',
'''_LIMC: dict = {}


def _limits(c, client_id: int) -> dict:
    _h = _LIMC.get(client_id)
    if _h and time.time() - _h[0] < 60:
        return dict(_h[1])
    row = c.execute("SELECT * FROM limits WHERE client_id = ?", (client_id,)).fetchone()''',
"кэш чтения")

sub('''            if row[k] is not None:
                out[k] = row[k]
    return out''',
'''            if row[k] is not None:
                out[k] = row[k]
    _LIMC[client_id] = (time.time(), dict(out))
    return out''',
"запись кэша")

sub('''def _set_limit(c, client_id: int, field: str, value):
    assert field in DEFAULTS''',
'''def _set_limit(c, client_id: int, field: str, value):
    assert field in DEFAULTS
    _LIMC.pop(client_id, None)''',
"сброс кэша")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
