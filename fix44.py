# -*- coding: utf-8 -*-
import pathlib, py_compile

P = pathlib.Path('/opt/pumprdr/tg.py')
s = P.read_text(encoding='utf-8')

A = '''    if not has_wallet:
        return InlineKeyboardMarkup(inline_keyboard=[
            [Btn("Подключить кошелёк", "m:add", "wal", "success")],
            [Btn("Как это работает", "m:guide", "help", "primary")]])'''
assert s.count(A) == 1, "kb_main guest anchor"

A2 = '''    if not has_wallet:
        return InlineKeyboardMarkup(inline_keyboard=[
            [Btn("Поиск токенов", "m:search", "hist", "primary")],
            [Btn("Копитрейдинг", "m:copy", "star", "primary"), Btn("Снайпы", "m:snipe", "rocket", "danger")],
            [Btn("Гайд", "m:guide", "hist", "primary"), Btn("Язык", "m:lang", "globe", "primary")],
            [Btn("Подключить кошелёк", "m:add", "wal", "success")]])'''
s = s.replace(A, A2)

B = '''                "<b>1.</b> Подключаешь кошелёк сид-фразой — фраза шифруется на сервере\\n"
                "<b>2.</b> Ищешь токен, смотришь карту, покупаешь\\n"
                "<b>3.</b> Стоп-лосс и тейк-профит закрывают сделку без тебя\\n"
                f"{DIV}\\n"
                "<i>Средства не уходят с твоего адреса — бот только подписывает сделки.</i>")'''
assert s.count(B) == 1, "guest text anchor"

B2 = '''                "<b>Смотри без кошелька:</b> поиск токенов, карты, графики, снайпы, копитрейдинг\\n"
                "<b>Кошелёк нужен только для сделок</b> — привяжи сид-фразой, когда захочешь купить\\n"
                f"{DIV}\\n"
                "<i>Фраза шифруется на сервере, средства остаются на твоём адресе.</i>")'''
s = s.replace(B, B2)

P.write_text(s, encoding='utf-8')
py_compile.compile(str(P), doraise=True)
print('patched, compiles OK')
