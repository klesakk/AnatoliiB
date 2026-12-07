import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
assert "_orig_qr" not in s
s = s.rstrip("\n") + '''

_QR_C: dict = {}
_orig_qr = _qr


def _qr(text: str, size: int = 320):
    key = (text, size)
    if key in _QR_C:
        _v = _QR_C[key]
        return _v.copy() if _v is not None else None
    _v = _orig_qr(text, size)
    if len(_QR_C) > 64:
        _QR_C.clear()
    _QR_C[key] = _v
    return _v.copy() if _v is not None else None
'''
c.write_text(s, encoding="utf-8")
print("qr ok")
t = pathlib.Path("tg.py"); g = t.read_text(encoding="utf-8")
a = '        if _CHART.get(ck) and time.time() - _CHART_AT.get(ck, 0) < 40:'
assert g.count(a) == 1
g = g.replace(a, '        if _CHART.get(ck) and time.time() - _CHART_AT.get(ck, 0) < 90:', 1)
t.write_text(g, encoding="utf-8")
print("warm ok")
