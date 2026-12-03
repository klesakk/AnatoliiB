import re
p = "services/i18n.py"
s = open(p, encoding="utf-8").read()

i = s.find("def localize(")
j = s.find("def word(")
assert i > 0 and j > i
s = s[:i] + '''_PAT = {}

def _pat(k: str):
    cp = _PAT.get(k)
    if cp is None:
        parts = [re.escape(x) for x in re.split(r"[^\\w]+", k) if x]
        cp = re.compile(r"[^\\w]*".join(parts), re.IGNORECASE)
        _PAT[k] = cp
    return cp

def localize(lang: str, text: str) -> str:
    if lang == "ru" or not lang:
        return text
    for k in sorted(BY_RU, key=len, reverse=True):
        tr = BY_RU[k].get(lang)
        if tr:
            text = _pat(k).sub(lambda m, t=tr: t, text)
    return text


''' + s[j:]

extra = '''
BY_RU.update({
"Проверка пройдена": {"en": "Checks passed", "zh": "检查通过", "es": "Checks ok", "tr": "Kontroller geçti"},
"Есть замечания": {"en": "Warnings", "zh": "有警告", "es": "Avisos", "tr": "Uyarılar"},
"Опасно": {"en": "Dangerous", "zh": "危险", "es": "Peligroso", "tr": "Tehlikeli"},
"права сняты, ликвидность на месте": {"en": "authorities revoked, liquidity present", "zh": "权限已撤销，流动性充足", "es": "permisos revocados, liquidez ok", "tr": "yetkiler kaldırıldı, likidite var"},
"данных о парах нет — токен новый или без пулов": {"en": "no pairs — new token or no pools", "zh": "无交易对——新币或无池", "es": "sin pares — token nuevo", "tr": "par yok — yeni token"},
"цена": {"en": "price", "zh": "价格", "es": "precio", "tr": "fiyat"},
"возраст": {"en": "age", "zh": "年龄", "es": "edad", "tr": "yaş"},
"держателей": {"en": "holders", "zh": "持有人", "es": "tenedores", "tr": "sahipler"},
"топ-10": {"en": "top-10", "zh": "前十", "es": "top-10", "tr": "top-10"},
"Куплено": {"en": "Bought", "zh": "已买入", "es": "Comprado", "tr": "Alındı"},
"Продано": {"en": "Sold", "zh": "已卖出", "es": "Vendido", "tr": "Satıldı"},
"Закрыто": {"en": "Closed", "zh": "已关闭", "es": "Cerrado", "tr": "Kapandı"},
"Позиция закрыта": {"en": "Position closed", "zh": "持仓已关闭", "es": "Posición cerrada", "tr": "Pozisyon kapandı"},
"Подтверждение": {"en": "Confirm", "zh": "确认", "es": "Confirmar", "tr": "Onay"},
"получишь": {"en": "you get", "zh": "获得", "es": "recibes", "tr": "alırsın"},
"проскальзывание": {"en": "slippage", "zh": "滑点", "es": "deslizamiento", "tr": "kayma"},
"маршрут": {"en": "route", "zh": "路由", "es": "ruta", "tr": "rota"},
"Не хватает SOL": {"en": "Not enough SOL", "zh": "SOL 不足", "es": "Falta SOL", "tr": "SOL yetersiz"},
"Выше лимита на сделку": {"en": "Above trade limit", "zh": "超过单笔限额", "es": "Sobre el límite", "tr": "Limit üstü"},
"Сделка не прошла": {"en": "Trade failed", "zh": "交易失败", "es": "Operación fallida", "tr": "İşlem başarısız"},
"Пришли адрес токена — соберу карту: цена, объёмы, ликвидность, держатели, проверка прав": {"en": "Send the token address — I will build a card: price, volume, liquidity, holders, checks", "zh": "发送代币地址——生成卡片：价格、成交、流动性、持有人、检查", "es": "Envía la dirección — armo la ficha con precio, volumen, liquidez", "tr": "Token adresini gönder — fiyat, hacim, likidite kartı hazırlarım"},
"Отправлено": {"en": "Sent", "zh": "已发送", "es": "Enviado", "tr": "Gönderildi"},
"Выведено": {"en": "Withdrawn", "zh": "已提现", "es": "Retirado", "tr": "Çekildi"},
"открытых нет": {"en": "none open", "zh": "无持仓", "es": "ninguna", "tr": "açık yok"},
"цена недоступна": {"en": "price unavailable", "zh": "价格不可用", "es": "precio no disponible", "tr": "fiyat yok"},
"нечего выводить": {"en": "nothing to send", "zh": "无可提现", "es": "nada que enviar", "tr": "gönderilecek yok"},
"закроет позицию при просадке — чем меньше, тем раньше выход": {"en": "closes on drawdown — smaller exits sooner", "zh": "回撤即平——越小越早", "es": "cierra en caída — menor es antes", "tr": "düşüşte kapatır — küçük daha erken"},
"закроет на росте, забирает профит без тебя": {"en": "closes on growth, takes profit for you", "zh": "上涨即平并止盈", "es": "cierra en subida y toma ganancia", "tr": "yükselişte kapatır, kâr alır"},
"потолок на одну покупку": {"en": "cap per single buy", "zh": "单次买入上限", "es": "tope por compra", "tr": "tek alım tavanı"},
"суммарный оборот за сутки": {"en": "daily turnover", "zh": "每日成交额", "es": "giro diario", "tr": "günlük hacim"},
"Подключаешь кошелёк сид-фразой — фраза шифруется на сервере": {"en": "Connect a wallet by seed — it is encrypted", "zh": "用助记词连接钱包——已加密", "es": "Conecta con frase semilla — se cifra", "tr": "Seed ile cüzdan bağla — şifrelenir"},
"Ищешь токен, смотришь карту, покупаешь": {"en": "Find a token, check the card, buy", "zh": "搜索代币，查看卡片，买入", "es": "Busca un token, mira la ficha, compra", "tr": "Token bul, kartı gör, al"},
"Стоп-лосс и тейк-профит закрывают сделку без тебя": {"en": "Stop-loss and take-profit close without you", "zh": "止损止盈自动平仓", "es": "Stop y take cierran solos", "tr": "Stop ve take senin yerine kapatır"},
"Средства не уходят с твоего адреса — бот только подписывает сделки.": {"en": "Funds stay on your address — the bot only signs.", "zh": "资金留在你的地址——机器人只签名。", "es": "Los fondos quedan en tu dirección.", "tr": "Fonlar adresinde kalır."},
"Позиция появляется после покупки и живёт, пока её не закроет стоп-лосс, тейк-профит или ты вручную.": {"en": "A position appears after a buy until stop, take or manual close.", "zh": "买入后出现持仓，直到止损、止盈或手动关闭。", "es": "La posición aparece tras comprar.", "tr": "Pozisyon alımdan sonra oluşur."},
"закрытие продаёт 100% по рынку": {"en": "closing sells 100% at market", "zh": "关闭即市价卖出 100%", "es": "cerrar vende 100% a mercado", "tr": "kapatma %100 satar"},
"Опиши проблему одним сообщением — уйдёт модераторам": {"en": "Describe the issue in one message — it goes to moderators", "zh": "一句话描述问题，发给版主", "es": "Describe el problema en un mensaje", "tr": "Sorunu tek mesajda yaz"},
"Выбери язык бота": {"en": "Choose the bot language", "zh": "选择机器人语言", "es": "Elige el idioma", "tr": "Bot dilini seç"},
"Меняется кнопкой": {"en": "Change it with the button", "zh": "可用按钮更改", "es": "Cámbialo con el botón", "tr": "Butonla değiştir"},
})
'''
if "BY_RU.update({" not in s:
    s = s + extra

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
