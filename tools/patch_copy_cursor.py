import pathlib

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

if "import os" not in s:
    s = "import os\n" + s
if "import json" not in s:
    s = "import json\n" + s

# 1) файл курсора и атомарные чтение/запись
old = "async def _ton_buys(addr: str, seen: set[str], cursor: dict) -> list[str]:"
assert s.count(old) == 1, "ton_buys def"
s = s.replace(old, '''CURSOR = os.path.join("data", "copy_cursor.json")


def _cur_all() -> dict:
    try:
        with open(CURSOR, "r", encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:
        return {}


def _cur_put(uid: int, target: str, cur: dict, seen: set) -> None:
    try:
        d = _cur_all()
        d[str(uid)] = {"target": target, "lt": int(cur.get("lt") or 0),
                       "seen": list(seen)[-50:]}
        p = CURSOR + ".tmp"
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(p, CURSOR)
    except Exception:
        pass


''' + old)

# 2) copy_loop: состояние из файла, запись после опроса
old = '''                uid = int(k)
                seen = _seen_ev.setdefault(uid, set())
                if _seen_tgt.get(uid) != target:
                    seen.clear()
                    _seen_tgt[uid] = target
                cur = _seen_cur.setdefault(uid, {})
                first = not seen
                mints = await _ton_buys(target, seen, cur)'''
assert s.count(old) == 1, "copy state"
s = s.replace(old, '''                uid = int(k)
                saved = await asyncio.to_thread(_cur_all)
                st = saved.get(str(uid)) or {}
                if (st.get("target") or "") != target:
                    st = {}
                cur = {"lt": int(st.get("lt") or 0)}
                seen = set(st.get("seen") or [])
                first = not seen and not cur["lt"]
                mints = await _ton_buys(target, seen, cur)
                await asyncio.to_thread(_cur_put, uid, target, cur, seen)''')

P.write_text(s, encoding="utf-8")
print("patched copy cursor")
