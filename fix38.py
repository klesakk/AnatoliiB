# fix38.py - fix argument order, final localize
# -*- coding: utf-8 -*-
import pathlib, py_compile, re

I18N = pathlib.Path('services/i18n.py')

BLOCK = r"""

# == FINAL ==
import inspect as _ins
_TRUE = globals().get("_ORIG_LOCALIZE") or localize
_P0 = list(_ins.signature(_TRUE).parameters)
_LANG_FIRST = "lang" in _P0[0].lower() or _P0[0].lower() in ("lg", "l")

def _call_true(lang, text):
    if _LANG_FIRST:
        return _TRUE(lang, text)
    return _TRUE(text, lang)

def localize(*args):
    a = args[0] if len(args) > 0 else ""
    b = args[1] if len(args) > 1 else None
    lang = None
    text = a
    if isinstance(a, str) and a in LANGS:
        lang, text = a, b
    elif isinstance(b, str) and b in LANGS:
        lang, text = b, a
    else:
        try:
            lang = CUR.get("v")
        except Exception:
            lang = None
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    if lang and lang != "ru":
        _d = _EXTRA.get(text.strip().lower())
        if _d and _d.get(lang):
            text = _d[lang]
        else:
            text = _EXTRA_PAT.sub(lambda m: (_EXTRA.get(m.group(0).lower()) or {}).get(lang) or m.group(0), text)
    try:
        out = _call_true(lang or "ru", text)
    except Exception:
        out = text
    if not isinstance(out, str):
        return out
    if lang == "ru" and re.search("[A-Za-z]", out):
        out = _en2ru(out)
    elif lang and lang != "ru" and re.search("[А-Яа-яЁё]", out):
        out = _words_pass(out, lang)
    out = re.sub(r"\?{2,}", "?", out)
    out = re.sub(r"!{2,}", "!", out)
    return out
"""

src = I18N.read_text(encoding='utf-8')
if '# == FINAL ==' in src:
    print('already patched')
else:
    I18N.write_text(src.rstrip() + '\n\n' + BLOCK, encoding='utf-8')
    print('FINAL layer appended')

py_compile.compile('services/i18n.py', doraise=True)
print('compiles OK')

import sys, importlib, inspect
sys.path.insert(0, '.')
i = importlib.import_module('services.i18n')
print('orig params:', list(inspect.signature(i._TRUE).parameters), 'lang_first:', i._LANG_FIRST)

cases = [
 ('ru', 'Transfer'), ('Transfer', 'ru'),
 ('en', 'Перевод'), ('Перевод', 'en'),
 ('zh', 'Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.'),
 ('en', 'Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.'),
 ('ru', 'Describe the issue in one message — it goes to moderators.'),
 ('en', 'Copytrating конкурируем чужой Wallet, Snipes ловят свежие монеты по нашим фильтрам, Limits держим риск.'),
 ('ru', 'Solana network'),
]
for lg, s in cases:
    print(lg, '|', s[:45], '=>', i.localize(lg, s)[:120])
