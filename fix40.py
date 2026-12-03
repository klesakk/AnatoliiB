# fix40.py - correct localize (lang, text)
# -*- coding: utf-8 -*-
import pathlib, py_compile, re

I18N = pathlib.Path('services/i18n.py')

BLOCK = r"""

# == FINAL2 ==
_CODES = {c for c, _ in LANGS}

def _cur_lang():
    try:
        import __main__
        return getattr(__main__, "CUR", {}).get("v")
    except Exception:
        return None

def localize(*args):
    lang = None
    text = ""
    if len(args) >= 2:
        a, b = args[0], args[1]
        if isinstance(a, str) and a in _CODES:
            lang, text = a, b
        elif isinstance(b, str) and b in _CODES:
            lang, text = b, a
        else:
            text = a
    elif len(args) == 1:
        text = args[0]
    if lang is None:
        lang = _cur_lang()
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    if not lang:
        return text
    if lang != "ru":
        _d = _EXTRA.get(text.strip().lower())
        if _d and _d.get(lang):
            text = _d[lang]
        else:
            text = _EXTRA_PAT.sub(lambda m: (_EXTRA.get(m.group(0).lower()) or {}).get(lang) or m.group(0), text)
    out = _ORIG_LOCALIZE(lang, text)
    if not isinstance(out, str):
        return out
    if lang == "ru":
        if re.search("[A-Za-z]", out):
            out = _en2ru(out)
    else:
        if re.search("[А-Яа-яЁё]", out):
            out = _words_pass(out, lang)
    out = re.sub(r"\?{2,}", "?", out)
    out = re.sub(r"!{2,}", "!", out)
    return out
"""

src = I18N.read_text(encoding='utf-8')
if '# == FINAL2 ==' in src:
    print('already patched')
else:
    I18N.write_text(src.rstrip() + '\n\n' + BLOCK, encoding='utf-8')
    print('FINAL2 appended')

py_compile.compile('services/i18n.py', doraise=True)
print('compiles OK')

import sys, importlib, __main__
sys.path.insert(0, '.')
i = importlib.import_module('services.i18n')

cases = [
 ('ru', 'Transfer'), ('Transfer', 'ru'),
 ('en', 'Перевод'), ('Перевод', 'en'),
 ('zh', 'Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.'),
 ('en', 'Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.'),
 ('ru', 'Describe the issue in one message — it goes to moderators.'),
 ('en', 'Copytrating конкурируем чужой Wallet, Snipes ловят свежие монеты по нашим фильтрам, Limits держим риск.'),
 ('ru', 'Solana network'),
 ('es', 'Guide'),
]
for lg, s in cases:
    print(lg, '|', s[:42], '=>', i.localize(lg, s)[:120])

__main__.CUR = {'v': 'ru'}
print('one-arg with CUR=ru:', i.localize('Wallets'))
