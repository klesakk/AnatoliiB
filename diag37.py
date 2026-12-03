# diag37.py
# -*- coding: utf-8 -*-
import pathlib, re, py_compile, subprocess, sys, time, ast, importlib

def head(t): print('\n=== ' + t + ' ===')

head('FILES')
for p in ('tg.py', 'services/i18n.py'):
    f = pathlib.Path(p)
    print(p, 'exists' if f.exists() else 'MISSING', f.stat().st_size if f.exists() else '', time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(f.stat().st_mtime)) if f.exists() else '')

head('PATCH FLAGS')
i = pathlib.Path('services/i18n.py').read_text(encoding='utf-8')
t = pathlib.Path('tg.py').read_text(encoding='utf-8')
for flag in ('# == WORDFALLBACK ==', '# == EN2RU ==', '# == EXTRA =='):
    print('i18n', flag, i.count(flag))
print('tg RENDERL10N', t.count('# == RENDERL10N =='))
print('tg render def', len(re.findall(r'^async def render|^def render', t, re.M)))
print('tg localize calls', t.count('localize('))

head('WHERE TEXT GOES TO TG')
for call in ('edit_message_caption(', 'edit_message_text(', 'send_message(', 'send_photo(', 'render('):
    print(call, t.count(call))

head('WHO SENDS CAPTIONS - sample lines')
for m in re.finditer(r'^.*(edit_message_caption|edit_message_text)\(.*$', t, re.M):
    print(' ', m.group(0).strip()[:150])

head('RENDER SIGNATURE')
for m in re.finditer(r'^(async )?def render\(.*$', t, re.M):
    print(' ', m.group(0).strip())
print('render( call sites:', len(re.findall(r'\brender\(', t)))

head('DESCRIPTION SENTENCE LOCATION')
for m in re.finditer(r'^.*Copytrating.*$', t, re.M):
    ln = t[:m.start()].count('\n') + 1
    print(' line', ln, ':', m.group(0).strip()[:200])

head('SOS HINT LOCATION')
for m in re.finditer(r'^.*Приложи адрес.*$', t, re.M):
    ln = t[:m.start()].count('\n') + 1
    print(' line', ln, ':', m.group(0).strip()[:200])

head('CUR / LANG')
for pat in ('CUR', 'LANG'):
    print(pat, 'in tg:', t.count(pat))

head('COMPILE')
for p in ('services/i18n.py', 'tg.py'):
    try:
        py_compile.compile(p, doraise=True); print(p, 'OK')
    except Exception as e:
        print(p, 'FAIL', e)

head('PROCESSES')
try:
    out = subprocess.run(['wmic','process','where',"name='python.exe'",'get','ProcessId,CommandLine'], capture_output=True, text=True).stdout
    for line in out.splitlines():
        if 'tg.py' in line:
            print(' ', line.strip()[:160])
except Exception as e:
    print(' wmic fail', e)

head('PROBE localize')
sys.path.insert(0, '.')
try:
    mod = importlib.import_module('services.i18n')
    for lang in ('en','ru'):
        for s in ('Transfer','Wallets','Copytrating конкурируем чужой Wallet, Snipes ловят свежие монеты по нашим фильтрам, Limits держим риск.','Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.'):
            try:
                print(' ', lang, '->', mod.localize(s, lang)[:110])
            except Exception as e:
                print(' ', lang, 'ERR', e)
except Exception as e:
    print(' import fail', e)
