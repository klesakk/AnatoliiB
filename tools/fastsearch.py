#!/usr/bin/env python3
"""Поиск: не блокировать ввод сетью, один сетевой путь, кэш результатов, прогрев."""
import pathlib, subprocess

TI = pathlib.Path("services/tokeninfo.py")
TG = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
ti = TI.read_text(encoding="utf-8")
tg = TG.read_text(encoding="utf-8")

def sub(buf, old, new, tag):
    if new and new in buf:
        print("уже есть:", tag); return buf
    n = buf.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    print("вставлено:", tag)
    return buf.replace(old, new, 1)

if "import threading" not in ti:
    lines = ti.split("\n")
    for i, ln in enumerate(lines):
        if ln.strip() == "import requests":
            lines.insert(i + 1, "import threading")
            break
    else:
        lines.insert(0, "import threading")
    ti = "\n".join(lines)
    print("вставлено: импорт threading")

ti = sub(ti,
'''_A = {"at": 0.0, "rows": []}
_A_TTL = 900


def _assets() -> list:''',
'''_A = {"at": 0.0, "rows": []}
_A_TTL = 900
_A_BUSY = {"on": False}


def _assets_safe() -> None:
    try:
        _assets_refresh()
    finally:
        _A_BUSY["on"] = False


def _assets_bg() -> list:
    """Текущие строки сразу, обновление — в фоне."""
    rows = _A["rows"]
    if (not rows or _t.time() - _A["at"] >= _A_TTL) and not _A_BUSY["on"]:
        _A_BUSY["on"] = True
        threading.Thread(target=_assets_safe, daemon=True).start()
    return rows


def warm() -> None:
    _assets_bg()


def _assets() -> list:
    return _assets_refresh()


def _assets_refresh() -> list:''',
"неблокирующий доступ")

ti = sub(ti, 'https://api.ston.fi/v1/assets", timeout=45',
             'https://api.ston.fi/v1/assets", timeout=12', "таймаут ston.fi")

ti = sub(ti, '_im = {a.get("mint"): a.get("icon") or "" for a in _assets()}',
             '_im = {a.get("mint"): a.get("icon") or "" for a in _assets_bg()}', "иконки без ожидания")

ti = sub(ti,
'''    want = "ton" if chain == "ton" else ("solana" if chain == "sol" else "")
    nets = [want] if want else ["ton", "solana"]''',
'''    want = "ton" if chain == "ton" else ("solana" if chain == "sol" else "")
    nets = ["ton"]''',
"один сетевой путь")

ti = sub(ti, 'def search(q: str, limit: int = 8, chain: str = "") -> list:',
'''_SR: dict = {}


def search(q: str, limit: int = 8, chain: str = "") -> list:
    k = ((q or "").strip().lower(), chain)
    h = _SR.get(k)
    if h and _t.time() - h[0] < 60:
        return h[1]
    rows = _search_uncached(q, limit, chain)
    if rows:
        if len(_SR) > 400:
            _SR.clear()
        _SR[k] = (_t.time(), rows)
    return rows


def _search_uncached(q: str, limit: int = 8, chain: str = "") -> list:''',
"кэш результатов")

tg = sub(tg, "    await startup_check(bot)",
'''    await startup_check(bot)
    asyncio.create_task(asyncio.to_thread(TI.warm))''', "прогрев на старте")

TI.write_text(ti, encoding="utf-8")
TG.write_text(tg, encoding="utf-8")
for f in ("services/tokeninfo.py", "tg.py"):
    subprocess.run([PY, "-m", "py_compile", f], check=True)
print("py_compile ok")
