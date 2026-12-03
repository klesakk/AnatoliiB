# -*- coding: utf-8 -*-
import pathlib, py_compile, re

I18N = pathlib.Path('/opt/pumprdr/services/i18n.py')

BLOCK = r"""

# == FINAL3 ==
_EN2RU_PAT = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in sorted(_EN2RU, key=len, reverse=True)) + r")\b", re.I)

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
if '# == FINAL3 ==' in src:
    print('already patched')
else:
    I18N.write_text(src.rstrip() + '\n\n' + BLOCK, encoding='utf-8')
    print('FINAL3 appended')

py_compile.compile(str(I18N), doraise=True)
print('compiles OK')

import sys, importlib, __main__
sys.path.insert(0, '/opt/pumprdr')
i = importlib.import_module('services.i18n')
for lg, s in (
    ('ru', 'Describe the issue in one message — it goes to moderators.'),
    ('ru', 'Transfer'), ('Transfer', 'ru'),
    ('en', 'Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.'),
    ('tr', 'Stop-loss'),
    ('ru', 'Solana network'),
):
    print(lg, '|', s[:45], '=>', i.localize(lg, s)[:120])
__main__.CUR = {'v': 'ru'}
print('one-arg CUR=ru:', i.localize('Guide'))
