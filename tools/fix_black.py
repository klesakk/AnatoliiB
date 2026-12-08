#!/usr/bin/env python3
import pathlib, subprocess

I = pathlib.Path("services/i18n.py")
s = I.read_text(encoding="utf-8")
if '"чёрном"' not in s:
    s = s.rstrip("\n") + "\n" + '\n'.join([
        '_EXTRA.setdefault("чёрном", {"en": "black", "zh": "黑", "es": "negro", "tr": "kara"})',
        'if not any("чёрном" == _k for _k, _ in _B):',
        '    _B.append(("чёрном", re.compile(re.escape("чёрном"), re.I)))',
        '_EXTRA_PAT = re.compile("|".join(_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)',
    ]) + "\n"
    I.write_text(s, encoding="utf-8")
    print("слово добавлено")
else:
    print("слово уже есть")

T = pathlib.Path("tg.py")
t = T.read_text(encoding="utf-8")
old = '\n        rows[0].append(Btn("pump", url=f"https://pump.fun/coin/{mint}"))'
assert t.count(old) == 1, "якорь pump: count=%d" % t.count(old)
T.write_text(t.replace(old, ""), encoding="utf-8")
print("кнопка pump убрана")

for f in ("services/i18n.py", "tg.py"):
    subprocess.run(["./.venv/bin/python", "-m", "py_compile", f], check=True)
print("py_compile ok")
