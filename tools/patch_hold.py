import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''async def pos_metrics(uid: int, pid: int, tf: str = "15"):'''
assert s.count(old) == 1, "metrics def"
s = s.replace(old, '''def _hold(meta: dict) -> int:
    try:
        v = int(meta.get("holders") or 0)
    except Exception:
        return 0
    if v < 0 or v > 1_000_000:
        return 0
    return v


async def pos_metrics(uid: int, pid: int, tf: str = "15"):''')

old = '''"closes": closes, "dur": dur, "tz": tz_of(uid), "holders": int(meta.get("holders") or 0),'''
assert s.count(old) == 1, "metrics holders"
s = s.replace(old, '''"closes": closes, "dur": dur, "tz": tz_of(uid), "holders": _hold(meta),''')

old = '''    if int(meta.get("holders") or 0):
        cap += f"👥 {int(meta['holders'])} холдеров\\n"'''
assert s.count(old) == 1, "incoming holders"
s = s.replace(old, '''    _hd = _hold(meta)
    if _hd:
        cap += f"👥 {_hd} холдеров\\n"''')

P.write_text(s, encoding="utf-8")
print("tg ok")

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''    d.text((56, 1000), "0% комиссии на вход", font=_f(30, True), fill=acc)
    d.text((56, 1040), "вход в один тап · t.me/pumprdr_bot", font=_f(19), fill=white)'''
assert s.count(old) == 1, "foot"
s = s.replace(old, '''    d.text((56, 994), "0% комиссии на вход", font=_f(30, True), fill=acc)
    d.text((56, 1044), "вход в один тап · t.me/pumprdr_bot", font=_f(19), fill=white)''')
P.write_text(s, encoding="utf-8")
print("chart ok")
