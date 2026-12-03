# fix35.py - EN -> RU layer for lang=ru
# -*- coding: utf-8 -*-
import re, pathlib, py_compile

I18N = pathlib.Path('services/i18n.py')

BLOCK = r"""

# == EN2RU ==
_EN2RU = {
"one tap in, stop out": "один тап — вход, стоп — выход",
"copytrating": "Копитрейдинг",
"copytrading": "Копитрейдинг",
"copytrade": "Копитрейд",
"token search": "Поиск токена",
"solana network": "Сеть Solana",
"txns 24h": "транз. 24ч",
"volume 24h": "объём 24ч",
"daily limit": "Дневной лимит",
"max position": "Макс. позиция",
"stop-loss": "Стоп-лосс",
"take-profit": "Тейк-профит",
"referral link": "Реф. ссылка",
"insufficient funds": "Недостаточно средств",
"invalid format": "Неверный формат",
"try again": "Попробуйте снова",
"market cap": "Капитализация",
"enter amount": "Введите сумму",
"transfer": "Перевод",
"positions": "Позиции",
"position": "Позиция",
"snipes": "Снайпы",
"snipe": "Снайп",
"limits": "Лимиты",
"referral": "Рефералы",
"referrals": "Рефералы",
"settings": "Настройки",
"language": "Язык",
"guide": "Гайд",
"wallets": "Кошельки",
"wallet": "Кошелёк",
"balance": "Баланс",
"deposit": "Пополнить",
"withdraw": "Вывести",
"send": "Отправить",
"receive": "Получить",
"buy": "Купить",
"sell": "Продать",
"open": "Открыть",
"close": "Закрыть",
"back": "Назад",
"cancel": "Отмена",
"confirm": "Подтвердить",
"done": "Готово",
"save": "Сохранить",
"custom": "Свой",
"amount": "Сумма",
"price": "Цена",
"volume": "Объём",
"liquidity": "Ликвидность",
"liq.": "ликв.",
"holders": "Держатели",
"age": "Возраст",
"chart": "График",
"scan": "Обзор",
"token": "Токен",
"trade": "Сделка",
"history": "История",
"profit": "Профит",
"limit": "Лимит",
"percent": "Процент",
"value": "Значение",
"main": "Главное",
"menu": "Меню",
"terminal": "Терминал",
"commission": "Комиссия",
"reward": "Награда",
"payout": "Выплата",
"moderator": "Модератор",
"support": "Поддержка",
"question": "Вопрос",
"russian": "Русский",
"english": "Английский",
"chinese": "Китайский",
"spanish": "Испанский",
"turkish": "Турецкий",
"error": "Ошибка",
"success": "Успешно",
"pending": "В ожидании",
"loading": "Загрузка",
"unavailable": "Недоступно",
"network": "Сеть",
"paper": "Бумажный",
"mode": "Режим",
"auto": "Авто",
"trailing": "Трейлинг",
"order": "Ордер",
"filter": "Фильтр",
"minimum": "Минимум",
"maximum": "Максимум",
"loss": "Убыток",
"entry": "Вход",
"exit": "Выход",
"quantity": "Количество",
"available": "Доступно",
"free": "Свободно",
"reserve": "Резерв",
"total": "Всего",
"spent": "Потрачено",
"received": "Получено",
"average": "Средняя",
"current": "Текущая",
"stats": "Статистика",
"profile": "Профиль",
"level": "Уровень",
"account": "Счёт",
"time": "Время",
"today": "Сегодня",
"now": "Сейчас",
"fast": "Быстро",
"off": "Выкл",
"on": "Вкл",
"change": "Изменить",
"delete": "Удалить",
"add": "Добавить",
"create": "Создать",
"import": "Импорт",
"copy": "Копировать",
"link": "Ссылка",
"invite": "Пригласить",
"friend": "Друг",
"earnings": "Заработок",
"active": "Активно",
"all": "Все",
"more": "Ещё",
"already": "Уже",
"only": "Только",
"very": "Очень",
"low": "Мало",
"many": "Много",
"data": "Данные",
"yes": "Да",
"no": "Нет",
"or": "Или",
"for": "Для",
"not": "Не",
"purchase": "Покупка",
"sale": "Продажа",
"analytics": "Аналитика",
"instant": "Мгновенно",
"secure": "Безопасно",
"smart": "Смарт",
"contract": "Контракт",
"audit": "Аудит",
"rating": "Рейтинг",
"trend": "Тренд",
"signal": "Сигнал",
"update": "Обновление",
"check": "Проверка",
"income": "Доход",
"invest": "Инвест",
"start": "Старт",
"welcome": "Добро пожаловать",
"later": "Позже",
"wait": "Подождите",
"and": "и",
}

_EN2RU_PAT = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in sorted(_EN2RU, key=len, reverse=True)) + r")\b", re.I)

def _en2ru(text):
    def rep(m):
        k = m.group(0)
        r = _EN2RU.get(k.lower())
        if r is None:
            return k
        if len(k) > 1 and k.isupper():
            return r.upper()
        if k[:1].isupper():
            return r[:1].upper() + r[1:]
        return r
    return _EN2RU_PAT.sub(rep, text)

_PREV_LOCALIZE = localize

def localize(text, lang=None):
    try:
        out = _PREV_LOCALIZE(text, lang) if lang else _PREV_LOCALIZE(text)
    except TypeError:
        out = _PREV_LOCALIZE(text)
    if not isinstance(out, str):
        return out
    lg = lang
    if not lg:
        try:
            lg = CUR.get("v")
        except Exception:
            lg = None
    if lg == "ru" and re.search("[A-Za-z]", out):
        out = _en2ru(out)
    return out
"""

src = I18N.read_text(encoding='utf-8')
if '# == EN2RU ==' in src:
    print('already patched')
else:
    I18N.write_text(src.rstrip() + '\n\n' + BLOCK, encoding='utf-8')
    print('EN2RU layer appended')

py_compile.compile('services/i18n.py', doraise=True)
print('compiles OK')

import sys, importlib
sys.path.insert(0, '.')
i = importlib.import_module('services.i18n')
for s in ('Transfer','Positions','Token search','Copytrading','Snipes','Limits','Referral','SOS','Settings','Language','Guide','Wallets · 4','Solana network','txns 24h','volume 24h','and 2','«One tap in, stop out»','Stop-loss','Max position'):
    print(repr(s), '->', repr(i.localize(s, 'ru')))
