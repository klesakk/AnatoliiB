import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''            if entry_px > 0:
                if lo <= entry_px <= hi:
                    ey = _y(entry_px)
                    for gx in range(x0, x1, 18):
                        od.line([gx, ey, gx + 9, ey], fill=(255, 255, 255, 150), width=2)
                    od.text((x0 + 10, ey - 19), "вход", font=_f(15, True), fill=(240, 244, 250))
                else:
                    el = ("вход %.8f ↑" if entry_px > hi else "вход %.8f ↓") % entry_px
                    tw3 = od.textlength(el, font=_f(15, True))
                    od.rounded_rectangle([x1 - tw3 - 16, y0 - 22, x1 - 4, y0 + 2], radius=6, fill=(10, 14, 20, 225))
                    od.text((x1 - 9, y0 - 19), el, font=_f(15, True), fill=(240, 244, 250), anchor="ra")
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            d = ImageDraw.Draw(img)
            if price_px > 0:
                py = _y(price_px)
                lab = _px(price_px)
                tw2 = d.textlength(lab, font=_f(16, True))
                d.rounded_rectangle([x1 - tw2 - 18, py - 13, x1 + 8, py + 13], radius=6, fill=acc)
                d.text((x1 - tw2 - 6, py - 10), lab, font=_f(16, True), fill=(8, 11, 16))
            d.line([x0, y1, x1, y1], fill="#1b2230")'''

assert s.count(old) == 1, "marks"
s = s.replace(old, '''            _ey = 0
            if entry_px > 0:
                if lo <= entry_px <= hi:
                    _ey = int(max(y0 + 22, min(y1 - 8, _y(entry_px))))
                    for gx in range(x0, x1, 18):
                        od.line([gx, _ey, gx + 9, _ey], fill=(255, 255, 255, 150), width=2)
                    _et = "вход %.8f" % entry_px
                    _ew = od.textlength(_et, font=_f(15, True)) + 18
                    od.rounded_rectangle([x0 + 8, _ey - 18, x0 + 8 + _ew, _ey + 2],
                                         radius=6, fill=(10, 14, 20, 225))
                    od.text((x0 + 17, _ey - 15), _et, font=_f(15, True), fill=(240, 244, 250))
                else:
                    el = ("вход %.8f ↑" if entry_px > hi else "вход %.8f ↓") % entry_px
                    tw3 = od.textlength(el, font=_f(15, True))
                    od.rounded_rectangle([x0 + 8, y0 + 6, x0 + 8 + tw3 + 18, y0 + 32],
                                         radius=6, fill=(10, 14, 20, 225))
                    od.text((x0 + 17, y0 + 9), el, font=_f(15, True), fill=(240, 244, 250))
            img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            d = ImageDraw.Draw(img)
            if price_px > 0:
                py = int(max(y0 + 24, min(y1 - 24, _y(price_px))))
                if _ey and abs(py - _ey) < 36:
                    py = int(min(y1 - 24, _ey + 38))
                lab = _px(price_px)
                tw2 = d.textlength(lab, font=_f(16, True))
                d.rounded_rectangle([x1 - tw2 - 18, py - 13, x1 + 8, py + 13], radius=6, fill=acc)
                d.text((x1 - tw2 - 6, py - 10), lab, font=_f(16, True), fill=(8, 11, 16))
            d.line([x0, y1, x1, y1], fill="#1b2230")''')

P.write_text(s, encoding="utf-8")
print("patched marks")
