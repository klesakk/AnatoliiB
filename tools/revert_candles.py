#!/usr/bin/env python3
import pathlib, subprocess

P = pathlib.Path("services/chart.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

def sub(old, new, tag, expect=1):
    global src
    n = src.count(old)
    assert n == expect, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new)
    print("откачено:", tag)

sub('''            if _cndl:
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
'''            od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (52,))
            od.line(pts, fill=acc + (70,), width=14, joint="curve")
            od.line(pts, fill=acc + (255,), width=6, joint="curve")''',
"pos_png")

sub('''        if _cndl:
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
'''        _od.polygon(_pts + [(_pts[-1][0], y1), (_pts[0][0], y1)], fill=acc + (46,))
        _od.line(_pts, fill=acc + (66,), width=12, joint="curve")
        img = Image.alpha_composite(img.convert("RGBA"), _ov).convert("RGB")
        d = ImageDraw.Draw(img)
        d.line(_pts, fill=acc, width=4, joint="curve")
        for _p2 in _pts[-2:]:
            d.ellipse([_p2[0] - 4, _p2[1] - 4, _p2[0] + 4, _p2[1] + 4], fill=acc)''',
"pos_chart")

sub('''        if not _cndl:
            d.text((x0 + 12, y0 + 12), "мало данных · свечи собираются", font=_f(16), fill=soft)''',
'''        d.text((x0 + 12, y0 + 12), "мало данных · свечи собираются", font=_f(16), fill=soft)''',
"плашка")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
