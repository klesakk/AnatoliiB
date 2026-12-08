#!/usr/bin/env python3
import pathlib, subprocess

I = pathlib.Path("services/i18n.py")
s = I.read_text(encoding="utf-8")
W = {
    "текущие": {"en": "current", "zh": "当前", "es": "actuales", "tr": "mevcut"},
    "строки": {"en": "rows", "zh": "行", "es": "filas", "tr": "satırlar"},
    "фоне": {"en": "background", "zh": "后台", "es": "fondo", "tr": "arka plan"},
}
add = []
for w, tr in W.items():
    if '"%s"' % w in s:
        continue
    add.append('_EXTRA.setdefault("%s", %s)' % (w, repr(tr).replace("'", '"')))
    add.append('if not any("%s" == _k for _k, _ in _B):' % w)
    add.append('    _B.append(("%s", re.compile(re.escape("%s"), re.I)))' % (w, w))
if add:
    add.append('_EXTRA_PAT = re.compile("|".join(_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)')
    I.write_text(s.rstrip("\n") + "\n\n" + "\n".join(add) + "\n", encoding="utf-8")
    print("добавлено:", len(add) // 3)
else:
    print("слова уже есть")
subprocess.run(["./.venv/bin/python", "-m", "py_compile", "services/i18n.py"], check=True)
print("py_compile ok")
