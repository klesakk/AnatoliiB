#!/usr/bin/env python3
"""Поиск: сначала локальный список токенов, сеть — только если не нашлось."""
import pathlib, subprocess

P = pathlib.Path("services/tokeninfo.py")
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

sub('''_SR: dict = {}''',
'''_SR: dict = {}


def _local_search(q: str, limit: int = 8) -> list:
    ql = (q or "").strip().lower()
    if len(ql) < 2:
        return []
    hits = []
    for a in _assets_bg():
        s = (a.get("symbol") or "").lower()
        n = (a.get("name") or "").lower()
        if s == ql:
            r = 0
        elif s.startswith(ql):
            r = 1
        elif ql in s:
            r = 2
        elif ql in n:
            r = 3
        else:
            continue
        hits.append((r, a))
    if not hits:
        return []
    hits.sort(key=lambda x: (x[0], -float(x[1].get("liq") or 0)))
    return [{"mint": a["mint"], "symbol": a.get("symbol") or "?", "name": a.get("name") or "",
             "chain": "ton", "liq": float(a.get("liq") or 0), "fdv": 0.0, "vol": 0.0,
             "price": "?", "chg24": 0.0, "icon": a.get("icon") or "", "pair": None}
            for _, a in hits[:limit]]''',
"локальный поиск")

sub('''    h = _SR.get(k)
    if h and _t.time() - h[0] < 60:
        return h[1]
    rows = _search_uncached(q, limit, chain)''',
'''    h = _SR.get(k)
    if h and _t.time() - h[0] < 60:
        return h[1]
    local = _local_search(q, limit)
    if local:
        if len(_SR) > 400:
            _SR.clear()
        _SR[k] = (_t.time(), local)
        return local
    rows = _search_uncached(q, limit, chain)''',
"порядок источников")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/tokeninfo.py"], check=True)
print("py_compile ok")
