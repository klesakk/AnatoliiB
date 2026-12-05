import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    n = len(data)
    step = (right - left) / max(n, 1)
    bw = max(1.4, min(step * 0.55, 22))'''
assert s.count(old) == 1, "bw"
s = s.replace(old, '''    n = len(data)
    step = (right - left) / max(n, 1)
    bw = max(1.4, min(step * 0.55, 22))
    if n < 6:
        bw = max(6.0, min(step * 0.38, 26.0))''')

old = '''    d.text((w - 26, h - 26), time.strftime("%H:%M МСК", time.gmtime(time.time() + 10800)), font=_f(10),
           fill=(58, 68, 82), anchor="ra")

    os.makedirs(DIR, exist_ok=True)'''
assert s.count(old) == 1, "foot"
s = s.replace(old, '''    d.text((w - 26, h - 26), time.strftime("%H:%M МСК", time.gmtime(time.time() + 10800)), font=_f(10),
           fill=(58, 68, 82), anchor="ra")

    if n < 6:
        msg = "мало данных · свечи собираются"
        tw = d.textlength(msg, font=_f(17, True))
        cx0 = (left + right) / 2 - tw / 2
        cy0 = (top + bot) / 2
        d.rounded_rectangle([cx0 - 18, cy0 - 19, cx0 + tw + 18, cy0 + 19], 10, fill=(10, 14, 20))
        d.text((cx0, cy0 - 10), msg, font=_f(17, True), fill=(150, 162, 178))

    os.makedirs(DIR, exist_ok=True)''')

P.write_text(s, encoding="utf-8")
print("patched sparse")
