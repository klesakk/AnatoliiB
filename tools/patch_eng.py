p = "services/engines.py"
s = open(p).read()

old = '''def _save_json(path: str, data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
'''
assert s.count(old) == 1
new = '''def _save_json(path: str, data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    try:
        os.chmod(path, 0o664)
    except Exception:
        pass
'''
s = s.replace(old, new)

old = '''def _recently_bought(mint: str, ttl: float = 180.0) -> bool:
    now = time.time()
    if len(_RECENT) > 500:
        for _k in [k for k, v in _RECENT.items() if v < now - ttl]:
            _RECENT.pop(_k, None)
    t = _RECENT.get(mint)
    return bool(t and now - t < ttl)


def _mark_bought(mint: str) -> None:
    _RECENT[mint] = time.time()
'''
assert s.count(old) == 1
new = '''def _recent_key(uid, mint: str) -> str:
    return "%s:%s" % (uid, mint) if uid else mint


def _recently_bought(mint: str, ttl: float = 180.0, uid=None) -> bool:
    now = time.time()
    for _k in [k for k, v in _RECENT.items() if v < now - ttl]:
        _RECENT.pop(_k, None)
    t = _RECENT.get(_recent_key(uid, mint))
    return bool(t and now - t < ttl)


def _mark_bought(mint: str, uid=None) -> None:
    _RECENT[_recent_key(uid, mint)] = time.time()
'''
s = s.replace(old, new)

old = '''            if _recently_bought(mint):
                return ("dup",)
            _mark_bought(mint)
'''
assert s.count(old) == 1
new = '''            if _recently_bought(mint, uid=uid):
                return ("dup",)
            _mark_bought(mint, uid=uid)
            _mark_bought(mint)
'''
s = s.replace(old, new)

old = '''                    for mint in mints[:3]:
                        if _recently_bought(mint):
                            continue
'''
assert s.count(old) == 1
new = '''                    for mint in mints[:3]:
                        if _recently_bought(mint, uid=uid):
                            continue
'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
