#!/usr/bin/env python3
"""_dbg под флаг CHART_DBG; убрать мёртвый trending и его дубль."""
import pathlib, subprocess

T = pathlib.Path("tg.py")
N = pathlib.Path("services/tokeninfo.py")
PY = "./.venv/bin/python"
t = T.read_text(encoding="utf-8")

old = '''def _dbg(msg: str):
    try:'''
new = '''_DBG_ON = bool(os.environ.get("CHART_DBG"))


def _dbg(msg: str):
    if not _DBG_ON:
        return
    try:'''
if new in t:
    print("уже есть: флаг _dbg")
else:
    assert t.count(old) == 1, "якорь _dbg: %d" % t.count(old)
    T.write_text(t.replace(old, new, 1), encoding="utf-8")
    print("вставлено: флаг _dbg")

src = N.read_text(encoding="utf-8")
lines = src.split("\n")
starts = [i for i, l in enumerate(lines) if l.startswith("def trending(")]
assert len(starts) == 3, "def trending: %d" % len(starts)

def bounds(s):
    e = s + 1
    while e < len(lines):
        ln = lines[e]
        if ln and not ln[0].isspace() and not ln.startswith("#"):
            break
        e += 1
    return s, e

b = [bounds(s) for s in starts]
if lines[b[1][0]:b[1][1]] == lines[b[2][0]:b[2][1]]:
    del lines[b[2][0]:b[2][1]]
    print("удалён дубль trending")
    b = b[:2]
del lines[b[0][0]:b[0][1]]
print("удалён мёртвый trending")
out = "\n".join(lines)
while "\n\n\n\n" in out:
    out = out.replace("\n\n\n\n", "\n\n\n")
N.write_text(out, encoding="utf-8")

for f in ("tg.py", "services/tokeninfo.py"):
    subprocess.run([PY, "-m", "py_compile", f], check=True)
print("py_compile ok")
