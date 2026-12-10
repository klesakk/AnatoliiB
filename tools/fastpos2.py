import io
p = "services/positions.py"
s = io.open(p, encoding="utf-8").read()
a = '''def current_price_ton(row) -> float:
    """Маржинальная цена в TON за жетон: последняя реальная сделка, затем резервы."""
    mint = _get(row, "mint")
    if not mint:
        return 0.0
    try:
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''_PC: dict = {}


def current_price_ton(row) -> float:
    """Цена в TON за жетон с коротким кэшем по минту."""
    mint = _get(row, "mint")
    if not mint:
        return 0.0
    hit = _PC.get(mint)
    if hit and time.time() - hit[0] < 15:
        return hit[1]
    v = _price_ton(mint, row)
    if len(_PC) > 800:
        _PC.clear()
    _PC[mint] = (time.time(), v)
    return v


def _price_ton(mint: str, row) -> float:
    try:
'''
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "services/ton_trading.py"
s2 = io.open(p2, encoding="utf-8").read()
c = 'params={"account": r, "limit": 12, "include_msg_body": "true"},\n'
assert s2.count(c) == 1, ("c", s2.count(c))
s2 = s2.replace(c, 'params={"account": r, "limit": 8, "include_msg_body": "true"},\n', 1)
d = "            if resp.status_code == 429:\n                time.sleep(0.5 * (_a + 1))\n"
assert s2.count(d) == 1, ("d", s2.count(d))
s2 = s2.replace(d, "            if resp.status_code == 429:\n                time.sleep(0.4 * (_a + 1))\n", 1)
io.open(p2, "w", encoding="utf-8").write(s2)

p3 = "tg.py"
s3 = io.open(p3, encoding="utf-8").read()
e = "        with ThreadPoolExecutor(4) as ex:\n            return list(ex.map(one, _part))\n"
assert s3.count(e) == 1, ("e", s3.count(e))
s3 = s3.replace(e, "        with ThreadPoolExecutor(8) as ex:\n            return list(ex.map(one, _part))\n", 1)
io.open(p3, "w", encoding="utf-8").write(s3)
print("ok")
