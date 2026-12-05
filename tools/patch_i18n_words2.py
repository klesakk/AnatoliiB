import pathlib

P = pathlib.Path("services/i18n.py")
s = P.read_text(encoding="utf-8")

ADD = r'''
PAIRS = [
 ('считается', {'en': 'is counted', 'zh': '按…计算', 'es': 'se cuenta', 'tr': 'hesaplanır'}),
 ('нетто-стоимости', {'en': 'net value', 'zh': '净值', 'es': 'valor neto', 'tr': 'net değer'}),
 ('считать', {'en': 'count', 'zh': '计算', 'es': 'contar', 'tr': 'saymak'}),
 ('просадкой', {'en': 'drawdown', 'zh': '回撤', 'es': 'caída', 'tr': 'düşüş'}),
]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_B = []
for _k in _EXTRA:
    _ptn = re.escape(_k)
    if _k and _k[0].isalnum():
        _ptn = r"(?<!\w)" + _ptn
    if _k and _k[-1].isalnum():
        _ptn = _ptn + r"(?!\w)"
    _B.append((len(_k), _ptn))
_B.sort(key=lambda x: -x[0])
_EXTRA_PAT = re.compile("|".join(_p for _, _p in _B), re.I)
'''

if "('нетто-стоимости'" not in s:
    P.write_text(s + ADD, encoding="utf-8")
    print("i18n2 ok")
else:
    print("already")
