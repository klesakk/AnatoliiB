# fix36.py - exact phrases + render chokepoint
# -*- coding: utf-8 -*-
import re, pathlib, py_compile

I18N = pathlib.Path('services/i18n.py')
TG = pathlib.Path('tg.py')

BLOCK = r"""

# == EXTRA ==
_WORDS["en"].update({"конкурир":"compete","чуж":"someone else's","лов":"catch","свеж":"fresh","наш":"our","держ":"hold","риск":"risk","прилож":"attach","хеш":"hash","транзакц":"transaction","сообщени":"message","опиш":"describe","уйд":"goes","уход":"goes","если":"if","проблем":"problem","одним":"one"})
_WORDS["zh"].update({"конкурир":"竞争","чуж":"他人的","лов":"抓","свеж":"新鲜","наш":"我们的","держ":"持有","риск":"风险","прилож":"附上","хеш":"哈希","транзакц":"交易","сообщени":"消息","опиш":"描述","уйд":"发送","уход":"发送","если":"如果","проблем":"问题","одним":"一条"})
_WORDS["es"].update({"конкурир":"competir","чуж":"de otro","лов":"atrapar","свеж":"fresco","наш":"nuestro","держ":"mantener","риск":"riesgo","прилож":"adjuntar","хеш":"hash","транзакц":"transacción","сообщени":"mensaje","опиш":"describir","уйд":"se envía","уход":"se envía","если":"si","проблем":"problema","одним":"uno"})
_WORDS["tr"].update({"конкурир":"rekabet","чуж":"başkasının","лов":"yakala","свеж":"yeni","наш":"bizim","держ":"tut","риск":"risk","прилож":"ekle","хеш":"hash","транзакц":"işlem","сообщени":"mesaj","опиш":"anlat","уйд":"gider","уход":"gider","если":"eğer","проблем":"sorun","одним":"tek"})

_EN2RU.update({"describe":"опиши","issue":"проблема","goes":"уходит","moderators":"модераторам","one":"один","tap":"тап","out":"выход","attach":"приложи","about":"по","trade":"сделке","message":"сообщением","stop":"стоп"})

_EXTRA = {
"copytrating конкурируем чужой wallet, snipes ловят свежие монеты по нашим фильтрам, limits держим риск.": {
 "en": "Copytrading races other wallets, Snipes catch fresh coins by our filters, Limits hold the risk.",
 "zh": "跟单追踪他人钱包，狙击按我们的筛选抓新币，限额控制风险。",
 "es": "Copytrading compite con otras carteras, Snipes atrapa monedas nuevas con nuestros filtros, Limits controla el riesgo.",
 "tr": "Copytrade başka cüzdanlarla yarışır, Snipes filtrelerimizle yeni coinleri yakalar, Limits riski tutar."},
"приложи адрес кошелька или хеш транзакции, если вопрос по сделке.": {
 "en": "Attach the wallet address or transaction hash if the question is about a trade.",
 "zh": "如果问题与交易有关，请附上钱包地址或交易哈希。",
 "es": "Adjunta la dirección de la cartera o el hash de la transacción si la pregunta es sobre una operación.",
 "tr": "Soru bir işlemle ilgiliyse cüzdan adresini veya işlem hash'ini ekle."},
"describe the issue in one message — it goes to moderators.": {
 "ru": "Опиши проблему одним сообщением — оно уйдёт модераторам.",
 "zh": "用一条消息描述问题——它会发送给版主。",
 "es": "Describe el problema en un mensaje — se envía a los moderadores.",
 "tr": "Sorunu tek mesajda anlat — moderatörlere gider."},
"one tap in, stop out": {
 "ru": "Один тап — вход, стоп — выход",
 "zh": "一键入场，止损出场",
 "es": "Un toque dentro, stop fuera",
 "tr": "Tek dokunuş giriş, stop çıkış"},
}

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)

_PREV2 = localize

def localize(text, lang=None):
    lg = lang
    if not lg:
        try:
            lg = CUR.get("v")
        except Exception:
            lg = None
    if isinstance(text, str) and lg:
        def rep(m):
            d = _EXTRA.get(m.group(0).lower())
            return d.get(lg) or m.group(0) if d else m.group(0)
        text = _EXTRA_PAT.sub(rep, text)
    try:
        return _PREV2(text, lang) if lang else _PREV2(text)
    except TypeError:
        return _PREV2(text)
"""

src = I18N.read_text(encoding='utf-8')
if '# == EXTRA ==' in src:
    print('i18n: already patched')
else:
    I18N.write_text(src.rstrip() + '\n\n' + BLOCK, encoding='utf-8')
    print('i18n: extra phrases + words appended')

py_compile.compile('services/i18n.py', doraise=True)
print('i18n compiles OK')

TG_BLOCK = r"""
# == RENDERL10N ==
import inspect as _insp
_ORIG_RENDER = render

async def render(*a, **kw):
    try:
        _ba = _insp.signature(_ORIG_RENDER).bind_partial(*a, **kw)
        for _n, _v in list(_ba.arguments.items()):
            if isinstance(_v, str) and len(_v) > 1 and re.search(r"[А-Яа-яЁёA-Za-z]", _v):
                _ba.arguments[_n] = i18n.localize(_v)
        _r = _ORIG_RENDER(*_ba.args, **_ba.kwargs)
        return (await _r) if _insp.isawaitable(_r) else _r
    except Exception:
        _r = _ORIG_RENDER(*a, **kw)
        return (await _r) if _insp.isawaitable(_r) else _r

"""

t = TG.read_text(encoding='utf-8')
if '# == RENDERL10N ==' in t:
    print('tg.py: already patched')
else:
    marker = 'if __name__ =='
    pos = t.find(marker)
    if pos < 0:
        print('FATAL: no __main__ block'); raise SystemExit(1)
    t = t[:pos] + TG_BLOCK + t[pos:]
    TG.write_text(t, encoding='utf-8')
    print('tg.py: render chokepoint inserted')

py_compile.compile('tg.py', doraise=True)
print('tg.py compiles OK')

import sys, importlib
sys.path.insert(0, '.')
i = importlib.import_module('services.i18n')
tests = [
 "Copytrating конкурируем чужой Wallet, Snipes ловят свежие монеты по нашим фильтрам, Limits держим риск.",
 "Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.",
 "Describe the issue in one message — it goes to moderators.",
 "«One tap in, stop out»",
]
for lang in ('en','ru','zh','es','tr'):
    print('---', lang)
    for s in tests:
        print('  ', i.localize(s, lang))
