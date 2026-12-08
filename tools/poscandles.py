#!/usr/bin/env python3
"""pos_png: свечи при наличии истории, линия только на тонких данных."""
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

sub('''        vals = [v for v in vals if v > 0]
        _a = float(entry_px or 0)''',
'''        vals = [v for v in vals if v > 0]
        _bars = []
        for x in list(chart)[-90:]:
            if isinstance(x, dict):
                try:
                    _h = float(x.get("h") or 0)
                    _l = float(x.get("l") or 0)
                    _o = float(x.get("o") or 0)
                    _c = float(x.get("c") or 0)
                except Exception:
                    continue
                if _h > _l > 0 and _o > 0 and _c > 0:
                    _bars.append((_o, _h, _l, _c))
        _cndl = len(_bars) >= 12
        _a = float(entry_px or 0)''',
"разбор баров")

sub('        if _flat:', '        if _flat and not _cndl:', "синусоида только без баров")

sub('''            od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (52,))
            od.line(pts, fill=acc + (70,), width=14, joint="curve")
            od.line(pts, fill=acc + (255,), width=6, joint="curve")''',
'''            if _cndl:
                _nb = len(_bars)
                _st = (x1 - x0) / max(_nb, 1)
                _bw = max(3.0, min(_st * 0.7, 26))
                for _i, (_o, _h, _l, _c) in enumerate(_bars):
                    _cx = x0 + _i * _st + _st / 2
                    _col = acc if _c >= _o else (231, 76, 60)
                    od.line([(_cx, _y(_h)), (_cx, _y(_l))], fill=_col + (190,), width=2)
                    _t2 = _y(max(_o, _c))
                    _b2 = _y(min(_o, _c))
                    od.rounded_rectangle([_cx - _bw / 2, _t2, _cx + _bw / 2,
                                          _t2 + max(_b2 - _t2, 2.5)],
                                         radius=min(3.0, _bw / 2), fill=_col + (235,))
            else:
                od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (52,))
                od.line(pts, fill=acc + (70,), width=14, joint="curve")
                od.line(pts, fill=acc + (255,), width=6, joint="curve")''',
"свечная ветка")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
