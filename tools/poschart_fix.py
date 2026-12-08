#!/usr/bin/env python3
"""pos_chart: определить _cndl и рисовать свечи при истории."""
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

sub('''        hi = max(_vals)
        lo = min(_vals)''',
'''        _cbars = []
        for _x in (data or []):
            if isinstance(_x, dict):
                try:
                    _hh = float(_x.get("h") or 0)
                    _ll = float(_x.get("l") or 0)
                    _oo = float(_x.get("o") or 0)
                    _cc = float(_x.get("c") or 0)
                except Exception:
                    continue
                if _hh > _ll > 0 and _oo > 0 and _cc > 0:
                    _cbars.append((_oo, _hh, _ll, _cc))
        _cndl = len(_cbars) >= 12
        hi = max(_vals)
        lo = min(_vals)''',
"определение _cndl")

sub('''        _od.polygon(_pts + [(_pts[-1][0], y1), (_pts[0][0], y1)], fill=acc + (46,))
        _od.line(_pts, fill=acc + (66,), width=12, joint="curve")
        img = Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB")
        d = ImageDraw.Draw(img)
        d.line(_pts, fill=acc, width=4, joint="curve")
        for _p2 in _pts[-2:]:
            d.ellipse([_p2[0] - 4, _p2[1] - 4, _p2[0] + 4, _p2[1] + 4], fill=acc)''',
'''        if _cndl:
            _nb2 = len(_cbars)
            _st2 = (x1 - x0) / max(_nb2, 1)
            _bw2 = max(3.0, min(_st2 * 0.7, 22))
            for _i2, (_oo, _hh, _ll, _cc) in enumerate(_cbars):
                _cx2 = x0 + _i2 * _st2 + _st2 / 2
                _col2 = acc if _cc >= _oo else (231, 76, 60)
                _od.line([(_cx2, _y(_hh)), (_cx2, _y(_ll))], fill=_col2 + (190,), width=2)
                _t3 = _y(max(_oo, _cc))
                _b3 = _y(min(_oo, _cc))
                _od.rounded_rectangle([_cx2 - _bw2 / 2, _t3, _cx2 + _bw2 / 2,
                                       _t3 + max(_b3 - _t3, 2.5)],
                                      radius=min(3.0, _bw2 / 2), fill=_col2 + (235,))
            img = Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB")
            d = ImageDraw.Draw(img)
        else:
            _od.polygon(_pts + [(_pts[-1][0], y1), (_pts[0][0], y1)], fill=acc + (46,))
            _od.line(_pts, fill=acc + (66,), width=12, joint="curve")
            img = Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB")
            d = ImageDraw.Draw(img)
            d.line(_pts, fill=acc, width=4, joint="curve")
            for _p2 in _pts[-2:]:
                d.ellipse([_p2[0] - 4, _p2[1] - 4, _p2[0] + 4, _p2[1] + 4], fill=acc)''',
"свечи в pos_chart")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
