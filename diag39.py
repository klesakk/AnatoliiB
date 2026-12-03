# diag39.py
# -*- coding: utf-8 -*-
import sys, importlib, inspect
sys.path.insert(0, '.')
i = importlib.import_module('services.i18n')

print('LANGS =', getattr(i, 'LANGS', 'NO LANGS'))
print('CUR =', getattr(i, 'CUR', 'NO CUR'))
print('has _ORIG_LOCALIZE:', hasattr(i, '_ORIG_LOCALIZE'))
print('_TRUE is:', i._TRUE)
print('signature:', inspect.signature(i._TRUE))
print('--- source of _TRUE ---')
try:
    src = inspect.getsource(i._TRUE)
    print(src[:2500])
except Exception as e:
    print('getsource fail:', e)

print('--- direct calls ---')
for args in (('Transfer', 'ru'), ('ru', 'Transfer'), ('Перевод', 'en'), ('en', 'Перевод')):
    try:
        print(args, '=>', repr(i._TRUE(*args))[:120])
    except Exception as e:
        print(args, 'ERR', type(e).__name__, e)

print('--- module-level wrappers ---')
for name in ('_ORIG_LOCALIZE', '_PREV_LOCALIZE', '_PREV2', 'localize'):
    fn = getattr(i, name, None)
    if fn is None:
        print(name, 'missing'); continue
    print(name, inspect.signature(fn))
