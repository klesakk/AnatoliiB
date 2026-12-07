import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('_MODEL_C: dict = {}', '''_MODEL_C: dict = {}
_IMG_C: dict = {}


def _net_img(url: str):
    hit = _IMG_C.get(url)
    if hit and time.time() - hit[0] < 300:
        return hit[1]
    try:
        rq = requests.get(url, timeout=10)
        if rq.status_code != 200:
            return None
        im = Image.open(io.BytesIO(rq.content)).convert("RGB")
    except Exception:
        return None
    if len(_IMG_C) > 40:
        _IMG_C.clear()
    _IMG_C[url] = (time.time(), im)
    return im''')
r('''            rq = requests.get(img_url, timeout=10)
            if rq.status_code == 200:
                src = Image.open(io.BytesIO(rq.content)).convert("RGB")
                bg = _cover(src, w, h)''',
  '''            src = _net_img(img_url)
            if src is not None:
                bg = _cover(src, w, h)''')
r('''        try:
            rq = requests.get(img_url, timeout=10)
            if rq.status_code == 200:
                _src = Image.open(io.BytesIO(rq.content)).convert("RGB")
        except Exception:
            _src = None''',
  '''        try:
            _src = _net_img(img_url)
        except Exception:
            _src = None''')
c.write_text(s, encoding="utf-8")
print("chart ok")
i = pathlib.Path("services/i18n.py"); q = i.read_text(encoding="utf-8")
a = '''    if not isinstance(text, str):
        text = "" if text is None else str(text)'''
assert q.count(a) == 1
q = q.replace(a, a + '''
    if lang == "ru" and not re.search("[A-Za-z]", text):
        return text''', 1)
i.write_text(q, encoding="utf-8")
print("i18n ok")
