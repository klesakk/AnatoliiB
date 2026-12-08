#!/usr/bin/env python3
"""Ценник уводить от линии входа по знаку, а не всегда вниз; плашку — вниз."""
import pathlib, subprocess

P = pathlib.Path("services/chart.py")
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

sub('''                if _ey and abs(py - _ey) < 36:
                    py = int(min(y1 - 24, _ey + 38))''',
'''                if _ey and abs(py - _ey) < 36:
                    py = _ey - 38 if price_px >= entry_px else _ey + 38
                    py = int(max(y0 + 24, min(y1 - 24, py)))''',
"ценник по знаку")

sub('''        d.text((x0 + 12, y0 + 12), "мало данных · свечи собираются", font=_f(16), fill=soft)''',
'''        d.text((x0 + 12, y1 - 26), "мало данных · свечи собираются", font=_f(16), fill=soft)''',
"плашка вниз")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
