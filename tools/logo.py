import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = '                    "sym": (pair.get("baseToken") or {}).get("symbol") or "?",\n'
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, a + '                    "img": (pair.get("info") or {}).get("imageUrl") or "",\n', 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "services/chart.py"
s2 = io.open(p2, encoding="utf-8").read()
b = '    img.save(path, "JPEG", quality=84)\n'
assert s2.count(b) == 1, ("b", s2.count(b))
c = '''    _lu = str(meta.get("img") or "")
    if _lu:
        try:
            _li = _net_img(_lu)
            if _li is not None:
                _ls = 62
                _lc = _cover(_li.convert("RGB"), _ls, _ls)
                _lm = Image.new("L", (_ls, _ls), 0)
                ImageDraw.Draw(_lm).rounded_rectangle([0, 0, _ls, _ls], 14, fill=255)
                _lx, _ly = w - _ls - 26, h - _ls - 24
                img.paste(_lc, (_lx, _ly), _lm)
                ImageDraw.Draw(img).rounded_rectangle(
                    [_lx, _ly, _lx + _ls, _ly + _ls], 14, outline=(44, 54, 68), width=2)
        except Exception:
            pass
'''
s2 = s2.replace(b, c + b, 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
