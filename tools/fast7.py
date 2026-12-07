import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
assert "_orig_shade" not in s
s = s.rstrip("\n") + '''

_SHADE_C: dict = {}
_orig_shade = _shade


def _shade(w: int, h: int):
    key = (w, h)
    hit = _SHADE_C.get(key)
    if hit is None:
        hit = _orig_shade(w, h)
        if len(_SHADE_C) > 6:
            _SHADE_C.clear()
        _SHADE_C[key] = hit
    return hit.copy()


_GRAD_C: dict = {}
_orig_grad = _grad


def _grad(w, h, c1, c2):
    key = (w, h, c1, c2)
    hit = _GRAD_C.get(key)
    if hit is None:
        hit = _orig_grad(w, h, c1, c2)
        if len(_GRAD_C) > 6:
            _GRAD_C.clear()
        _GRAD_C[key] = hit
    return hit.copy()
'''
c.write_text(s, encoding="utf-8")
print("cached")
