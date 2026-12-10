p = "/opt/pumprdr/services/chart.py"
s = open(p).read()
old = '''def exit_png(pct: int, pnl_pct: float, spent: float, worth: float, unit: str,
             sym: str, sig: str, name: str = "", img_url: str = "",
             w: int = 1000, h: int = 1000) -> str:'''
assert s.count(old) == 1
s = s.replace(old, '''def exit_png(pct: int, pnl_pct: float, spent: float, worth: float, unit: str,
             sym: str, sig: str, name: str = "", img_url: str = "",
             entry_px: float = 0.0, price_px: float = 0.0,
             w: int = 1000, h: int = 1000) -> str:''')

old = '''    py = 762
    d.rounded_rectangle([56, py, w - 56, py + 148], radius=28, fill="#0d141c",'''
assert s.count(old) == 1
new = '''    if entry_px > 0 or price_px > 0:
        import math as _mm
        _cx0, _cx1, _cy0, _cy1 = 56, w - 56, 592, 742
        _ea = entry_px or price_px
        _eb = price_px or _ea
        _lo2, _hi2 = min(_ea, _eb), max(_ea, _eb)
        if _hi2 - _lo2 <= (_hi2 or 1.0) * 0.0012:
            _q2 = (_hi2 or 1.0) * 0.0022
            _hi2 += _q2
            _lo2 -= _q2
        _pd2 = (_hi2 - _lo2) * 0.15
        _hi2 += _pd2
        _lo2 -= _pd2

        def _yy2(v):
            return _cy1 - max(0.0, min(1.0, (float(v) - _lo2) / (_hi2 - _lo2))) * (_cy1 - _cy0)
        _n2 = 64
        _pts2 = []
        for _k3 in range(_n2):
            _t3 = _k3 / (_n2 - 1)
            _wv = _mm.sin(_t3 * _mm.pi * 3.0) * _mm.sin(_t3 * _mm.pi) * ((_hi2 - _lo2) * 0.10)
            _pts2.append((_cx0 + _t3 * (_cx1 - _cx0), _yy2(_ea + (_eb - _ea) * _t3 + _wv)))
        d.line(_pts2, fill=acc, width=3, joint="curve")
        _ey = _yy2(_ea)
        for _gx in range(_cx0, _cx1, 14):
            d.line([_gx, _ey, _gx + 7, _ey], fill=tuple(int(c * 0.6) for c in acc))
        d.polygon([(_cx1 - 8, _ey - 8), (_cx1 - 8, _ey + 8), (_cx1 + 6, _ey)], fill=acc)

    py = 762
    d.rounded_rectangle([56, py, w - 56, py + 148], radius=28, fill="#0d141c",'''
s = s.replace(old, new)
open(p, "w").write(s)
print("chart patched")
