import re

LANGS = [("ru", "🇷🇺 Русский"), ("en", "🇬🇧 English"), ("zh", "🇨🇳 中文"),
         ("es", "🇪🇸 Español"), ("tr", "🇹🇷 Türkçe")]
DEFAULT = "en"

BY_RU = {
"Подключить кошелёк": {"en": "Connect wallet", "zh": "连接钱包", "es": "Conectar cartera", "tr": "Cüzdan bağla"},
"Как это работает": {"en": "How it works", "zh": "如何运作", "es": "Cómo funciona", "tr": "Nasıl çalışır"},
"Купить": {"en": "Buy", "zh": "买入", "es": "Comprar", "tr": "Al"},
"Продать": {"en": "Sell", "zh": "卖出", "es": "Vender", "tr": "Sat"},
"Позиции": {"en": "Positions", "zh": "持仓", "es": "Posiciones", "tr": "Pozisyonlar"},
"Баланс": {"en": "Balance", "zh": "余额", "es": "Saldo", "tr": "Bakiye"},
"Кошелёк": {"en": "Wallet", "zh": "钱包", "es": "Cartera", "tr": "Cüzdan"},
"Настройки": {"en": "Settings", "zh": "设置", "es": "Ajustes", "tr": "Ayarlar"},
"История": {"en": "History", "zh": "历史", "es": "Historial", "tr": "Geçmiş"},
"Помощь": {"en": "Help", "zh": "帮助", "es": "Ayuda", "tr": "Yardım"},
"Меню": {"en": "Menu", "zh": "菜单", "es": "Menú", "tr": "Menü"},
"Назад": {"en": "Back", "zh": "返回", "es": "Atrás", "tr": "Geri"},
"Отмена": {"en": "Cancel", "zh": "取消", "es": "Cancelar", "tr": "İptal"},
"Перевод": {"en": "Transfer", "zh": "转账", "es": "Transferir", "tr": "Transfer"},
"Поиск токенов": {"en": "Token search", "zh": "搜索代币", "es": "Buscar token", "tr": "Token ara"},
"Копитрейдинг": {"en": "Copytrading", "zh": "跟单", "es": "Copytrading", "tr": "Kopya"},
"Снайпы": {"en": "Snipes", "zh": "狙击", "es": "Snipes", "tr": "Snipe"},
"Лимитки": {"en": "Limits", "zh": "限额", "es": "Límites", "tr": "Limitler"},
"Рефералка": {"en": "Referral", "zh": "推荐", "es": "Referidos", "tr": "Referans"},
"Гайд": {"en": "Guide", "zh": "指南", "es": "Guía", "tr": "Rehber"},
"Показать фразу": {"en": "Show phrase", "zh": "显示助记词", "es": "Ver frase", "tr": "Cümleyi göster"},
"Отвязать": {"en": "Unlink", "zh": "解绑", "es": "Desvincular", "tr": "Ayır"},
"Вывести": {"en": "Withdraw", "zh": "提现", "es": "Retirar", "tr": "Çek"},
"Закрыть": {"en": "Close", "zh": "关闭", "es": "Cerrar", "tr": "Kapat"},
"Своё значение": {"en": "Custom", "zh": "自定义", "es": "Personalizado", "tr": "Özel"},
"Своя доля": {"en": "Custom share", "zh": "自定义比例", "es": "Parte custom", "tr": "Özel pay"},
"Своя сумма": {"en": "Custom amount", "zh": "自定义金额", "es": "Importe custom", "tr": "Özel miktar"},
"Поделиться": {"en": "Share", "zh": "分享", "es": "Compartir", "tr": "Paylaş"},
"Запросить выплату": {"en": "Request payout", "zh": "申请提现", "es": "Pedir pago", "tr": "Ödeme iste"},
"Включить": {"en": "Enable", "zh": "开启", "es": "Activar", "tr": "Aç"},
"Выключить": {"en": "Disable", "zh": "关闭", "es": "Desactivar", "tr": "Kapat"},
"Выключить": {"en": "Disable", "zh": "关闭", "es": "Desactivar", "tr": "Kapat"},
"Указать кошелёк": {"en": "Set wallet", "zh": "设置钱包", "es": "Fijar cartera", "tr": "Cüzdan seç"},
"Подключить ещё": {"en": "Add another", "zh": "再添加", "es": "Añadir otra", "tr": "Bir tane daha"},
"Вся сеть": {"en": "Network", "zh": "网络", "es": "Red", "tr": "Ağ"},
"Сеть Solana": {"en": "Solana network", "zh": "Solana 网络", "es": "Red Solana", "tr": "Solana ağı"},
"сделок 24ч": {"en": "txns 24h", "zh": "24小时交易", "es": "txns 24h", "tr": "24s işlem"},
"объём 24ч": {"en": "volume 24h", "zh": "24小时成交", "es": "volumen 24h", "tr": "24s hacim"},
"торговый терминал мемкоинов на Solana": {"en": "memecoin terminal on Solana", "zh": "Solana 模因币终端",
    "es": "terminal de memecoins en Solana", "tr": "Solana memecoin terminali"},
"«Вход в один тап, выход по стопу»": {"en": "One tap in, stop out", "zh": "一键买入，止损离场",
    "es": "Entra en un toque, sal con stop", "tr": "Tek dokunuşla gir, stopla çık"},
"Подключение кошелька": {"en": "Connect wallet", "zh": "连接钱包", "es": "Conectar cartera", "tr": "Cüzdan bağla"},
"Пришли сид-фразу одним сообщением.": {"en": "Send the seed phrase in one message.",
    "zh": "一条消息发送助记词。", "es": "Envía la frase semilla en un mensaje.", "tr": "Seed cümleyi tek mesajda gönder."},
"12 или 24 слова через пробел. Сообщение сразу удалю, фразу зашифрую.": {"en": "12 or 24 words separated by spaces. I delete the message and encrypt the phrase.",
    "zh": "12 或 24 个单词，空格分隔。消息删除并加密。", "es": "12 o 24 palabras. Borro el mensaje y cifro la frase.",
    "tr": "12 veya 24 kelime. Mesajı silerim, cümleyi şifrelerim."},
"Кошелёк с деньгами — тот, что уже используешь. Переводить ничего не нужно.": {"en": "Use the wallet you already trade with. Nothing to transfer.",
    "zh": "用你已在使用的钱包，无需转账。", "es": "Usa la cartera que ya usas. No hay que transferir nada.",
    "tr": "Zaten kullandığın cüzdanı kullan. Transfer gerekmez."},
"Сколько SOL?": {"en": "How much SOL?", "zh": "多少 SOL？", "es": "¿Cuánto SOL?", "tr": "Ne kadar SOL?"},
"Сколько SOL тратить на один снайп? От 0.001 до 10.": {"en": "How much SOL per snipe? 0.001 to 10.",
    "zh": "每次狙击花多少 SOL？0.001–10", "es": "¿Cuánto SOL por snipe? 0.001 a 10", "tr": "Snipe başına kaç SOL? 0.001–10"},
"фильтр ликвидности": {"en": "liquidity filter", "zh": "流动性过滤", "es": "filtro de liquidez", "tr": "likidite filtresi"},
"сумма входа": {"en": "entry size", "zh": "买入金额", "es": "tamaño de entrada", "tr": "giriş miktarı"},
"статус": {"en": "status", "zh": "状态", "es": "estado", "tr": "durum"},
"включено": {"en": "on", "zh": "开启", "es": "activo", "tr": "açık"},
"выключено": {"en": "off", "zh": "关闭", "es": "inactivo", "tr": "kapalı"},
"источник": {"en": "source", "zh": "来源", "es": "origen", "tr": "kaynak"},
"размер копии": {"en": "copy size", "zh": "复制比例", "es": "tamaño de copia", "tr": "kopya boyutu"},
"приглашено": {"en": "invited", "zh": "已邀请", "es": "invitados", "tr": "davet"},
"начислено": {"en": "earned", "zh": "已赚", "es": "ganado", "tr": "kazanç"},
"выплачено": {"en": "paid", "zh": "已付", "es": "pagado", "tr": "ödendi"},
"к выплате": {"en": "due", "zh": "待付", "es": "pendiente", "tr": "ödenecek"},
"стоп-лосс": {"en": "stop-loss", "zh": "止损", "es": "stop-loss", "tr": "stop"},
"тейк-профит": {"en": "take-profit", "zh": "止盈", "es": "take-profit", "tr": "take"},
"макс. позиция": {"en": "max position", "zh": "最大仓位", "es": "posición máx.", "tr": "maks pozisyon"},
"дневной лимит": {"en": "daily limit", "zh": "每日限额", "es": "límite diario", "tr": "günlük limit"},
"итого": {"en": "total", "zh": "合计", "es": "total", "tr": "toplam"},
"получатель": {"en": "recipient", "zh": "收款人", "es": "destinatario", "tr": "alıcı"},
"и ещё": {"en": "and", "zh": "还有", "es": "y", "tr": "ve"},
"режим: бумажный": {"en": "paper mode", "zh": "模拟模式", "es": "modo papel", "tr": "kağıt mod"},
"Язык": {"en": "Language", "zh": "语言", "es": "Idioma", "tr": "Dil"},
"Кошельки": {"en": "Wallets", "zh": "钱包", "es": "Carteras", "tr": "Cüzdanlar"},
"кошельков": {"en": "wallets", "zh": "钱包", "es": "carteras", "tr": "cüzdan"},
"бот запущен": {"en": "bot started", "zh": "机器人已启动", "es": "bot iniciado", "tr": "bot başladı"},
"Копитрейдинг копирует чужой кошелёк, Снайпы ловят свежие минты, Лимитки держат риск": {"en": "Copytrading mirrors a wallet, Snipes catch fresh mints, Limits cap the risk", "zh": "跟单复制钱包，狙击捕捉新币，限额控制风险", "es": "Copytrading copia una cartera, Snipes cazan mints, Límites controlan el riesgo", "tr": "Kopya cüzdanı izler, Snipe yeni mint yakalar, Limit riski tutar"},
"Копитрейдинг копирует чужой кошелёк, Снайпы ловят свежие миты, Лимитки держат риск": {"en": "Copytrading mirrors a wallet, Snipes catch mints, Limits cap risk", "zh": "跟单复制钱包，狙击捕捉新币，限额控制风险", "es": "Copytrading copia cartera, Snipes cazan mints, Límites limitan riesgo", "tr": "Kopya cüzdanı izler, Snipe mint yakalar, Limit riski tutar"},
"Аккаунт": {"en": "Account", "zh": "账户", "es": "Cuenta", "tr": "Hesap"},
"Сохранено": {"en": "Saved", "zh": "已保存", "es": "Guardado", "tr": "Kaydedildi"},
"Максимальная позиция": {"en": "Max position", "zh": "最大仓位", "es": "Posición máxima", "tr": "Maks pozisyon"},
"Дневной лимит": {"en": "Daily limit", "zh": "每日限额", "es": "Límite diario", "tr": "Günlük limit"},
}

_PAT = {}

def _pat(k: str):
    cp = _PAT.get(k)
    if cp is None:
        parts = [re.escape(x) for x in re.split(r"[^\w]+", k) if x]
        cp = re.compile(r"[^\w]*".join(parts), re.IGNORECASE)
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


def word(lang: str, ru: str) -> str:
    if ru in BY_RU:
        return BY_RU[ru].get(lang, ru)
    low = ru.lower()
    for k, v in BY_RU.items():
        if k.lower() == low:
            return v.get(lang, ru)
    return ru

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

GUIDE = {
"ru": "❓ <b>Гайд</b>\n\n<b>Подключение</b>\nПрисылаешь сид-фразу — из неё выводится адрес, фраза шифруется и стирается из чата. Средства остаются на твоём адресе, бот лишь подписывает сделки.\n\n<b>Карта токена</b>\nПеред покупкой показываю цену, капитализацию, ликвидность, объёмы, динамику, возраст, держателей и проверку прав. График — по кнопке.\n\n<b>Выход</b>\n25 / 50 / 100% или своей долей — по рынку, либо автоматически: стоп-лосс и тейк-профит срабатывают без тебя, каждые 10 секунд.\n\n<b>Деньги</b>\nВывод в один тап на любой адрес. Держи 0.005–0.01 SOL на комиссии и ренту.\n\n<b>Рефералка</b>\nС каждого процента комиссии приглашённого тебе идёт часть. Начисленное копится, заявка на выплату — кнопкой в разделе.\n\n<b>Комиссия</b>\n1% с продажи, при покупке 0.",
"en": "❓ <b>Guide</b>\n\n<b>Connect</b>\nSend the seed phrase — the address is derived from it, the phrase is encrypted and deleted. Funds stay on your address, the bot only signs.\n\n<b>Token card</b>\nBefore buying I show price, market cap, liquidity, volume, momentum, age, holders and authority checks. Chart by button.\n\n<b>Exit</b>\n25 / 50 / 100% or a custom share at market, or automatically: stop-loss and take-profit fire without you every 10 seconds.\n\n<b>Money</b>\nWithdraw in one tap to any address. Keep 0.005–0.01 SOL for fees and rent.\n\n<b>Referral</b>\nYou get a share of every fee percent your invitee pays. It accrues, payout by button.\n\n<b>Fee</b>\n1% on sells, 0 on buys.",
"zh": "❓ <b>指南</b>\n\n<b>连接</b>\n发送助记词，由它生成地址，助记词加密并删除。资金留在你的地址，机器人只签名。\n\n<b>代币卡片</b>\n买入前显示价格、市值、流动性、成交、走势、年龄、持有人与权限检查。图表用按钮。\n\n<b>退出</b>\n市价 25 / 50 / 100% 或自定义比例，或自动：止损止盈每 10 秒触发。\n\n<b>资金</b>\n一键提现到任意地址。留 0.005–0.01 SOL 付手续费。\n\n<b>推荐</b>\n你从被邀请人的手续费中抽成，累计后可申请提现。\n\n<b>手续费</b>\n卖出 1%，买入 0。",
"es": "❓ <b>Guía</b>\n\n<b>Conexión</b>\nEnvía la frase semilla, de ella sale la dirección, se cifra y se borra. Los fondos quedan en tu dirección, el bot solo firma.\n\n<b>Ficha del token</b>\nAntes de comprar muestro precio, capitalización, liquidez, volumen, impulso, edad, tenedores y checks. Gráfico por botón.\n\n<b>Salida</b>\n25 / 50 / 100% o parte custom a mercado, o automático: stop y take saltan solos cada 10 segundos.\n\n<b>Dinero</b>\nRetira en un toque a cualquier dirección. Deja 0.005–0.01 SOL para comisiones.\n\n<b>Referidos</b>\nRecibes parte de cada comisión de tu invitado. Se acumula y se pide por botón.\n\n<b>Comisión</b>\n1% al vender, 0 al comprar.",
"tr": "❓ <b>Rehber</b>\n\n<b>Bağlantı</b>\nSeed cümleyi gönder, adres ondan üretilir, cümle şifrelenir ve silinir. Fonlar adresinde kalır, bot sadece imzalar.\n\n<b>Token kartı</b>\nAlımdan önce fiyat, piyasa değeri, likidite, hacim, ivme, yaş, sahipler ve yetki kontrollerini gösteririm. Grafik butonla.\n\n<b>Çıkış</b>\nPiyasadan %25 / 50 / 100 veya özel pay, ya da otomatik: stop ve take her 10 saniyede çalışır.\n\n<b>Para</b>\nTek dokunuşla herhangi bir adrese çek. Komisyon için 0.005–0.01 SOL tut.\n\n<b>Referans</b>\nDavetlinin komisyonundan pay alırsın. Birikir, butonla talep edilir.\n\n<b>Komisyon</b>\nSatışta %1, alımda 0.",
}

BY_RU.update({
"Дальше сделку защищают стоп-лосс и тейк-профит из настроек.": {"en": "Stop-loss and take-profit protect it next.", "zh": "之后由止损止盈保护。", "es": "Stop y take la protegen.", "tr": "Sonra stop ve take korur."},
"на адресе": {"en": "on the address", "zh": "地址上", "es": "en la dirección", "tr": "adreste"},
"лимит сделки": {"en": "trade limit", "zh": "单笔限额", "es": "límite", "tr": "işlem limiti"},
"кнопки считаются от свободного баланса": {"en": "buttons scale from free balance", "zh": "按钮按可用余额计算", "es": "los botones van por saldo libre", "tr": "butonlar boş bakiyeye göre"},
"токен": {"en": "token", "zh": "代币", "es": "token", "tr": "token"},
"сумма": {"en": "amount", "zh": "金额", "es": "importe", "tr": "miktar"},
"Купить — вход в токен с этого адреса": {"en": "Buy — enter a token from this address", "zh": "买入——从此地址进入代币", "es": "Comprar — entrar con esta dirección", "tr": "Al — bu adresten token al"},
"Вывести — SOL на любой адрес": {"en": "Withdraw — SOL to any address", "zh": "提现——SOL 到任意地址", "es": "Retirar — SOL a cualquier dirección", "tr": "Çek — herhangi bir adrese SOL"},
"Фраза — резервная копия доступа": {"en": "Phrase — backup of access", "zh": "助记词——访问备份", "es": "Frase — respaldo de acceso", "tr": "Cümle — erişim yedeği"},
"баланс не отвечает, попробуй позже": {"en": "balance not responding, try later", "zh": "余额无响应，稍后再试", "es": "el saldo no responde", "tr": "bakiye yanıt vermiyor"},
"ни один адрес не ответил — RPC перегружен, повтори через минуту": {"en": "no address answered — RPC busy, retry in a minute", "zh": "所有地址无响应——RPC 繁忙", "es": "ninguna dirección respondió", "tr": "hiçbir adres yanıt vermedi"},
"С каждого процента комиссии приглашённого тебе идёт часть. Начисление идёт с продаж, покупки бесплатны.": {"en": "You get a share of every fee percent your invitee pays, charged on sells only.", "zh": "你从被邀请人的手续费中抽成，仅在卖出时。", "es": "Recibes parte de la comisión de tu invitado, solo en ventas.", "tr": "Davetlinin komisyonundan pay alırsın, sadece satışta."},
"Пришли адрес кошелька, за которым следить": {"en": "Send the wallet address to follow", "zh": "发送要跟随的钱包地址", "es": "Envía la cartera a seguir", "tr": "İzlenecek cüzdanı gönder"},
"Бот повторяет покупки выбранного кошелька своим размером": {"en": "The bot repeats buys of that wallet with its own size", "zh": "机器人按自己的仓位复制其买入", "es": "El bot repite sus compras", "tr": "Bot onun alımlarını tekrarlar"},
"Бот слушает свежие минты и покупает сам, если минт проходит фильтры и проверку прав": {"en": "The bot listens to fresh mints and buys if they pass filters and checks", "zh": "机器人监听新币，通过检查后买入", "es": "El bot escucha mints y compra si pasan filtros", "tr": "Bot yeni mintleri dinler ve geçerse alır"},
"Фильтр — это глубина пула: ниже $5K двигаешь цену сам, выше $50K уже поздно. Сумма — сколько тратить на вход.": {"en": "Filter is pool depth: under $5K you move price, over $50K it is late. Size is what you spend.", "zh": "过滤是池深：低于 $5K 你会推动价格，高于 $50K 已晚。", "es": "El filtro es profundidad: bajo $5K mueves precio.", "tr": "Filtre havuz derinliği: $5K altında fiyatı oynatırsın."},
"Свежие минты — самый высокий риск. Держи макс. позицию маленькой.": {"en": "Fresh mints are the highest risk. Keep max position small.", "zh": "新币风险最高，保持小额。", "es": "Los mints nuevos son riesgo alto.", "tr": "Yeni mintler en yüksek risk. Maks pozisyonu küçük tut."},
"Пришли адрес токена — начну проверку.": {"en": "Send the token address — I will start checks.", "zh": "发送代币地址——开始检查。", "es": "Envía la dirección — empiezo checks.", "tr": "Token adresini gönder — kontrole başlarım."},
"Подойдёт и ссылка pump.fun: адрес вытащу сам.": {"en": "A pump.fun link works too, I extract the address.", "zh": "pump.fun 链接也可以。", "es": "Un enlace de pump.fun también sirve.", "tr": "pump.fun linki de olur."},
"Сначала подключи кошелёк": {"en": "Connect a wallet first", "zh": "先连接钱包", "es": "Conecta una cartera primero", "tr": "Önce cüzdan bağla"},
"кошелёк потерялся, начни заново": {"en": "wallet lost, start over", "zh": "钱包丢失，重新开始", "es": "cartera perdida", "tr": "cüzdan kayboldu"},
})

BY_RU.update({
"Выбери кошелёк": {"en": "Pick a wallet", "zh": "选择钱包", "es": "Elige cartera", "tr": "Cüzdan seç"},
"у каждого свой баланс и позиции": {"en": "each has its own balance and positions", "zh": "各有余额与持仓", "es": "cada una con su saldo", "tr": "her birinin kendi bakiyesi"},
"Пришли адрес получателя.": {"en": "Send the recipient address.", "zh": "发送收款地址。", "es": "Envía la dirección destino.", "tr": "Alıcı adresini gönder."},
"Комиссию сети платит кошелёк-отправитель.": {"en": "Network fee is paid by the sending wallet.", "zh": "网络费由发送钱包支付。", "es": "La comisión la paga la cartera origen.", "tr": "Ağ ücretini gönderen cüzdan öder."},
"собираю данные по токену…": {"en": "collecting token data…", "zh": "正在收集数据…", "es": "recopilando datos…", "tr": "veri toplanıyor…"},
"Фраза не подошла": {"en": "Phrase rejected", "zh": "助记词无效", "es": "Frase rechazada", "tr": "Cümle reddedildi"},
"Проверь: 12 или 24 слова, все из словаря, без опечаток и лишних символов.": {"en": "Check: 12 or 24 dictionary words, no typos or extra symbols.", "zh": "检查：12 或 24 个词典单词，无错字。", "es": "Revisa: 12 o 24 palabras, sin errores.", "tr": "Kontrol: 12 veya 24 kelime, hatasız."},
"Пришли заново одним сообщением.": {"en": "Send again in one message.", "zh": "重新一条消息发送。", "es": "Envía de nuevo en un mensaje.", "tr": "Tek mesajda tekrar gönder."},
"Позиция": {"en": "Position", "zh": "持仓", "es": "Posición", "tr": "Pozisyon"},
"Сколько SOL? (или «всё»)": {"en": "How much SOL? (or \u00aball\u00bb)", "zh": "多少 SOL？（或“全部”）", "es": "¿Cuánto SOL? (o «todo»)", "tr": "Ne kadar SOL? (veya «hepsi»)"},
"оставлю ~": {"en": "keeping ~", "zh": "预留 ~", "es": "dejo ~", "tr": "~ tutarım"},
"Сколько процентов позиции продать? От 1 до 100.": {"en": "What percent to sell? 1 to 100.", "zh": "卖多少百分比？1–100。", "es": "¿Qué porcentaje vender? 1 a 100.", "tr": "Yüzde kaç satılsın? 1–100."},
"Нужно число от 1 до 100.": {"en": "Number from 1 to 100.", "zh": "需要 1–100 的数字。", "es": "Número del 1 al 100.", "tr": "1–100 arası sayı."},
"Выбери язык бота · Choose your language · 选择语言 · Elige idioma · Dil seç": {"en": "Pick the bot language", "zh": "选择机器人语言", "es": "Elige el idioma del bot", "tr": "Bot dilini seç"},
"в меню": {"en": "in the menu", "zh": "在菜单中", "es": "en el menú", "tr": "menüde"},
"допустимо от": {"en": "allowed from", "zh": "允许", "es": "permitido desde", "tr": "izin verilen"},
"Заявка на выплату": {"en": "Payout request", "zh": "提现申请", "es": "Solicitud de pago", "tr": "Ödeme talebi"},
"клиент": {"en": "client", "zh": "客户", "es": "cliente", "tr": "müşteri"},
"Сеть Solana": {"en": "Solana network", "zh": "Solana 网络", "es": "Red Solana", "tr": "Solana ağı"},
"Отправлено, ответим в чат": {"en": "Sent, we will reply", "zh": "已发送", "es": "Enviado, respondemos", "tr": "Gönderildi"},
"выплата": {"en": "payout", "zh": "支付", "es": "pago", "tr": "ödeme"},
"Сначала подключи кошелёк": {"en": "Connect a wallet first", "zh": "先连接钱包", "es": "Conecta una cartera", "tr": "Önce cüzdan bağla"},
"кошелёк-отправитель": {"en": "sending wallet", "zh": "发送钱包", "es": "cartera origen", "tr": "gönderen cüzdan"},
"Сумма": {"en": "Amount", "zh": "金额", "es": "Importe", "tr": "Miktar"},
"Максимальная позиция": {"en": "Max position", "zh": "最大仓位", "es": "Posición máxima", "tr": "Maks pozisyon"},
"Дневной лимит": {"en": "Daily limit", "zh": "每日限额", "es": "Límite diario", "tr": "Günlük limit"},
"Укажи кошелёк": {"en": "Set a wallet", "zh": "设置钱包", "es": "Indica cartera", "tr": "Cüzdan belirt"},
})

BY_RU.update({
"ликв.": {"en": "liq.", "zh": "流动性", "es": "liq.", "tr": "lik."},
"5м": {"en": "5m", "zh": "5分", "es": "5m", "tr": "5d"},
"1ч": {"en": "1h", "zh": "1时", "es": "1h", "tr": "1s"},
"6ч": {"en": "6h", "zh": "6时", "es": "6h", "tr": "6s"},
"24ч": {"en": "24h", "zh": "24时", "es": "24h", "tr": "24s"},
"график": {"en": "chart", "zh": "图表", "es": "gráfico", "tr": "grafik"},
"обзор": {"en": "scan", "zh": "扫描", "es": "escaneo", "tr": "tarama"},
"потолок одной покупки, выше него сделка не пройдёт": {"en": "cap for a single buy, above it the trade is blocked", "zh": "单次买入上限，超过即拒绝", "es": "tope por compra, por encima se bloquea", "tr": "tek alım tavanı, üstünde işlem engellenir"},
"сколько всего можно потратить за сутки": {"en": "how much can be spent per day", "zh": "每日可花费上限", "es": "cuánto se puede gastar al día", "tr": "günde ne kadar harcanabilir"},
"на каком росте фиксировать профит": {"en": "at what growth to take profit", "zh": "在多少涨幅止盈", "es": "con qué subida tomar ganancia", "tr": "hangi artışta kâr alınır"},
"чем меньше — тем раньше выход и меньше потерь на падении": {"en": "smaller exits sooner with less loss", "zh": "越小越早，亏损更小", "es": "menor sale antes con menos pérdida", "tr": "küçük daha erken çıkar"},
"Возраст": {"en": "Age", "zh": "年龄", "es": "Edad", "tr": "Yaş"},
"держателей": {"en": "holders", "zh": "持有人", "es": "tenedores", "tr": "sahip"},
"топ-10": {"en": "top-10", "zh": "前十", "es": "top-10", "tr": "top-10"},
})



# == WORDFALLBACK ==
_PAIRS = [
("баланс","balance","余额","saldo","bakiye"),
("кошел","wallet","钱包","cartera","cüzdan"),
("адрес","address","地址","dirección","adres"),
("пополн","deposit","充值","depositar","yatır"),
("вывест","withdraw","提现","retirar","çek"),
("перевод","transfer","转账","transferencia","transfer"),
("отправ","send","发送","enviar","gönder"),
("получ","receive","接收","recibir","al"),
("позиц","position","仓位","posición","pozisyon"),
("открыт","open","开仓","abrir","aç"),
("закрыт","close","平仓","cerrar","kapat"),
("куп","buy","买入","comprar","al"),
("прода","sell","卖出","vender","sat"),
("цена","price","价格","precio","fiyat"),
("объём","volume","成交量","volumen","hacim"),
("объем","volume","成交量","volumen","hacim"),
("ликвидн","liquidity","流动性","liquidez","likidite"),
("ликв","liq.","流动性","liq.","likidite"),
("ликвидац","liquidation","清算","liquidación","tasfiye"),
("капитализ","market cap","市值","capitalización","piyasa değeri"),
("держател","holders","持有者","tenedores","sahipler"),
("возраст","age","年龄","edad","yaş"),
("график","chart","图表","gráfico","grafik"),
("обзор","scan","扫描","escaneo","tarama"),
("токен","token","代币","token","token"),
("монет","coin","币","moneda","coin"),
("сделк","trade","交易","operación","işlem"),
("истори","history","历史","historial","geçmiş"),
("настро","settings","设置","ajustes","ayarlar"),
("стоп-лосс","stop-loss","止损","stop-loss","stop-loss"),
("стоп","stop","止损","stop","stop"),
("тейк","take-profit","止盈","take-profit","take-profit"),
("профит","profit","利润","ganancia","kâr"),
("лимит","limit","限额","límite","limit"),
("дневн","daily","每日","diario","günlük"),
("макс","max","最大","máx","maks"),
("процент","percent","百分比","porcentaje","yüzde"),
("сумм","amount","金额","cantidad","miktar"),
("ввест","enter","输入","introducir","gir"),
("свой","custom","自定义","personalizado","özel"),
("значени","value","值","valor","değer"),
("сохран","save","保存","guardar","kaydet"),
("назад","back","返回","atrás","geri"),
("отмен","cancel","取消","cancelar","iptal"),
("подтверд","confirm","确认","confirmar","onayla"),
("готов","done","完成","hecho","tamam"),
("главн","main","主","principal","ana"),
("меню","menu","菜单","menú","menü"),
("терминал","terminal","终端","terminal","terminal"),
("снайп","snipe","狙击","snipe","snipe"),
("копитрейд","copytrade","跟单","copytrade","copytrade"),
("реферал","referral","推荐","referido","referans"),
("реф","ref","推荐","ref","ref"),
("комисси","commission","佣金","comisión","komisyon"),
("наград","reward","奖励","recompensa","ödül"),
("выплат","payout","提现","pago","ödeme"),
("модератор","moderator","版主","moderador","moderatör"),
("поддержк","support","支持","soporte","destek"),
("вопрос","question","问题","pregunta","soru"),
("гайд","guide","指南","guía","rehber"),
("руководств","guide","指南","guía","rehber"),
("язык","language","语言","idioma","dil"),
("русск","Russian","俄语","ruso","Rusça"),
("английск","English","英语","inglés","İngilizce"),
("китайск","Chinese","中文","chino","Çince"),
("испанск","Spanish","西班牙语","español","İspanyolca"),
("турецк","Turkish","土耳其语","turco","Türkçe"),
("ошибк","error","错误","error","hata"),
("успешн","success","成功","éxito","başarılı"),
("ожидан","pending","等待","pendiente","bekliyor"),
("загрузк","loading","加载","cargando","yükleniyor"),
("недоступн","unavailable","不可用","no disponible","kullanılamaz"),
("сеть","network","网络","red","ağ"),
("солана","Solana","Solana","Solana","Solana"),
("бумажн","paper","模拟","papel","kağıt"),
("режим","mode","模式","modo","mod"),
("авто","auto","自动","auto","otomatik"),
("трейл","trailing","追踪","trailing","takip"),
("ордер","order","订单","orden","emir"),
("фильтр","filter","筛选","filtro","filtre"),
("минимальн","minimum","最小","mínimo","minimum"),
("максимальн","maximum","最大","máximo","maksimum"),
("прибыл","profit","利润","ganancia","kâr"),
("убыт","loss","亏损","pérdida","zarar"),
("вход","entry","入场","entrada","giriş"),
("выход","exit","出场","salida","çıkış"),
("количеств","quantity","数量","cantidad","miktar"),
("доступн","available","可用","disponible","mevcut"),
("свободн","free","空闲","libre","serbest"),
("резерв","reserve","储备","reserva","rezerv"),
("всего","total","总计","total","toplam"),
("потрачен","spent","已花费","gastado","harcanan"),
("получен","received","已收到","recibido","alınan"),
("средн","average","平均","promedio","ortalama"),
("текущ","current","当前","actual","güncel"),
("итог","total","总计","total","toplam"),
("статист","stats","统计","estadísticas","istatistik"),
("профил","profile","资料","perfil","profil"),
("уровен","level","等级","nivel","seviye"),
("депозит","deposit","充值","depósito","depozito"),
("счет","account","账户","cuenta","hesap"),
("время","time","时间","tiempo","zaman"),
("сегодня","today","今天","hoy","bugün"),
("сейчас","now","现在","ahora","şimdi"),
("быстр","fast","快","rápido","hızlı"),
("включ","on","开","activar","aç"),
("выключ","off","关","desactivar","kapat"),
("измен","change","更改","cambiar","değiştir"),
("удал","delete","删除","eliminar","sil"),
("добав","add","添加","añadir","ekle"),
("созда","create","创建","crear","oluştur"),
("импорт","import","导入","importar","içe aktar"),
("копиров","copy","复制","copiar","kopyala"),
("ссылк","link","链接","enlace","bağlantı"),
("приглаш","invite","邀请","invitar","davet"),
("друг","friend","好友","amigo","arkadaş"),
("заработ","earnings","收益","ganancias","kazanç"),
("активн","active","活跃","activo","aktif"),
("все","all","全部","todo","tümü"),
("ещё","more","更多","más","daha"),
("уже","already","已经","ya","zaten"),
("только","only","仅","solo","sadece"),
("очень","very","很","muy","çok"),
("мало","low","低","bajo","az"),
("много","many","多","mucho","çok"),
("данн","data","数据","datos","veri"),
("нет","no","无","no","yok"),
("да","yes","是","sí","evet"),
("или","or","或","o","veya"),
("для","for","为","para","için"),
("от","from","从","de","den"),
("до","to","到","a","e"),
("на","on","在","en","üzerinde"),
("по","by","按","por","ile"),
("и","and","和","y","ve"),
("с","with","与","con","ile"),
("в","in","在","en","içinde"),
("не","not","不","no","değil"),
("покупк","purchase","购买","compra","alım"),
("продаж","sale","出售","venta","satış"),
("аналитик","analytics","分析","análisis","analitik"),
("мгновен","instant","即时","instantáneo","anında"),
("безопасн","secure","安全","seguro","güvenli"),
("смарт","smart","智能","inteligente","akıllı"),
("контракт","contract","合约","contrato","sözleşme"),
("аудит","audit","审计","auditoría","denetim"),
("рейтинг","rating","评分","calificación","puan"),
("тренд","trend","趋势","tendencia","trend"),
("сигнал","signal","信号","señal","sinyal"),
("обновлен","update","更新","actualización","güncelleme"),
("проверк","check","检查","verificación","kontrol"),
("доход","income","收入","ingreso","gelir"),
("инвест","invest","投资","invertir","yatırım"),
("старт","start","开始","inicio","başlat"),
("приветств","welcome","欢迎","bienvenido","hoş geldin"),
("добро пожаловать","welcome","欢迎","bienvenido","hoş geldin"),
("недостаточн","insufficient","不足","insuficiente","yetersiz"),
("средств","funds","资金","fondos","bakiye"),
("неверн","invalid","无效","inválido","geçersiz"),
("формат","format","格式","formato","format"),
("попробу","try","尝试","intentar","dene"),
("снова","again","再","otra vez","tekrar"),
("позже","later","稍后","más tarde","sonra"),
("подожд","wait","等待","espera","bekle"),
("секунд","sec","秒","seg","sn"),
("минут","min","分","min","dk"),
("час","hour","小时","hora","saat"),
("дней","days","天","días","gün"),
("недел","week","周","semana","hafta"),
("месяц","month","月","mes","ay"),
("год","year","年","año","yıl"),
]

_WORDS = {"en":{}, "zh":{}, "es":{}, "tr":{}}
for _s,_en,_zh,_es,_tr in _PAIRS:
    _WORDS["en"][_s]=_en; _WORDS["zh"][_s]=_zh; _WORDS["es"][_s]=_es; _WORDS["tr"][_s]=_tr

_TOK = re.compile(r"[А-Яа-яЁё][А-Яа-яЁё\-]*")

def _tr_token(tok, lang):
    low = tok.lower().replace("ё", "е")
    d = _WORDS.get(lang) or {}
    r = d.get(low)
    if r is None:
        for k in range(len(low), 2, -1):
            if low[:k] in d:
                r = d[low[:k]]
                break
    if r is None:
        return tok
    if len(tok) > 1 and tok.isupper():
        return r.upper()
    if tok[:1].isupper():
        return r[:1].upper() + r[1:]
    return r

def _words_pass(text, lang):
    return _TOK.sub(lambda m: _tr_token(m.group(0), lang), text)

_ORIG_LOCALIZE = localize

def localize(text, lang=None):
    try:
        out = _ORIG_LOCALIZE(text, lang) if lang else _ORIG_LOCALIZE(text)
    except TypeError:
        out = _ORIG_LOCALIZE(text)
    if not isinstance(out, str):
        return out
    lg = lang
    if not lg:
        try:
            lg = CUR.get("v")
        except Exception:
            lg = None
    if lg and lg != "ru" and re.search("[А-Яа-яЁё]", out):
        out = _words_pass(out, lg)
    out = re.sub(r"\?{2,}", "?", out)
    out = re.sub(r"!{2,}", "!", out)
    return out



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
"nott": "Не",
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



# == EXTRA ==
_WORDS["en"].update({"конкурир":"compete","чуж":"someone else's","лов":"catch","свеж":"fresh","наш":"our","держ":"hold","риск":"risk","прилож":"attach","хеш":"hash","транзакц":"transaction","сообщени":"message","опиш":"describe","уйд":"goes","уход":"goes","если":"if","проблем":"problem","одним":"one"})
_WORDS["zh"].update({"конкурир":"竞争","чуж":"他人的","лов":"抓","свеж":"新鲜","наш":"我们的","держ":"持有","риск":"风险","прилож":"附上","хеш":"哈希","транзакц":"交易","сообщени":"消息","опиш":"描述","уйд":"发送","уход":"发送","если":"如果","проблем":"问题","одним":"一条"})
_WORDS["es"].update({"конкурир":"competir","чуж":"de otro","лов":"atrapar","свеж":"fresco","наш":"nuestro","держ":"mantener","риск":"riesgo","прилож":"adjuntar","хеш":"hash","транзакц":"transacción","сообщени":"mensaje","опиш":"describir","уйд":"se envía","уход":"se envía","если":"si","проблем":"problema","одним":"uno"})
_WORDS["tr"].update({"конкурир":"rekabet","чуж":"başkasının","лов":"yakala","свеж":"yeni","наш":"bizim","держ":"tut","риск":"risk","прилож":"ekle","хеш":"hash","транзакц":"işlem","сообщени":"mesaj","опиш":"anlat","уйд":"gider","уход":"gider","если":"eğer","проблем":"sorun","одним":"tek"})

_EN2RU.update({"describe":"опиши","issue":"проблема","goes":"уходит","moderators":"модераторам","one":"один","tap":"тап","out":"выход","attach":"приложи","about":"по","trade":"сделке","message":"сообщением","stop":"стоп"})

_EXTRA = {
    "агрегатор": {"en": "aggregator", "zh": "聚合器", "es": "agregador", "tr": "toplayici"},
    "дали": {"en": "gave", "zh": "给了", "es": "dieron", "tr": "verdi"},

    "занят": {"en": "busy", "zh": "忙", "es": "ocupado", "tr": "mesgul"},

    "платит": {"en": "pays", "zh": "支付", "es": "paga", "tr": "oder"},
    "большая": {"en": "most of", "zh": "大部分", "es": "la mayor", "tr": "buyuk"},
    "сдачей": {"en": "as change", "zh": "作为找零", "es": "como cambio", "tr": "para ustu"},
    "реально": {"en": "actually", "zh": "实际", "es": "realmente", "tr": "gercekte"},
    "невыгоден": {"en": "is not worth it", "zh": "不划算", "es": "no conviene", "tr": "dezavantajli"},
    "комиссия": {"en": "fee", "zh": "手续费", "es": "comision", "tr": "komisyon"},
    "съест": {"en": "will eat", "zh": "吃掉", "es": "se comera", "tr": "yer"},
    "почти": {"en": "almost", "zh": "几乎", "es": "casi", "tr": "neredeyse"},
    "всё": {"en": "everything", "zh": "全部", "es": "todo", "tr": "hersey"},
    "нормально": {"en": "normal", "zh": "正常", "es": "normal", "tr": "normal"},
    "растёт": {"en": "grows", "zh": "涨", "es": "sube", "tr": "yukselir"},

    "чёрн": {"en": "black", "zh": "黑", "es": "negro", "tr": "kara"},

    "кнопка": {"en": "button", "zh": "按钮", "es": "boton", "tr": "dugme"},
    "устарела": {"en": "is stale", "zh": "已过期", "es": "esta obsoleta", "tr": "eskidi"},
    "сохранилось": {"en": "saved", "zh": "已保存", "es": "se guardo", "tr": "kaydedildi"},
    "обновился": {"en": "refreshed", "zh": "已刷新", "es": "se actualizo", "tr": "yenilendi"},

    "вход": {"en": "entry", "zh": "入场", "es": "entrada", "tr": "giris"},
    "выход": {"en": "exit", "zh": "出场", "es": "salida", "tr": "cikis"},
    "входа": {"en": "entries", "zh": "入场数", "es": "entradas", "tr": "giris"},
    "самом": {"en": "the very", "zh": "最", "es": "el mismisimo", "tr": "en"},
    "старте": {"en": "start", "zh": "开始", "es": "inicio", "tr": "baslangic"},
    "пока": {"en": "while", "zh": "当", "es": "mientras", "tr": "surece"},
    "вертикаль": {"en": "vertical", "zh": "竖线", "es": "vertical", "tr": "dikey"},

    "налогом": {"en": "with an exit tax", "zh": "有出场税", "es": "con impuesto de salida", "tr": "cikis vergili"},
    "отсекаются": {"en": "are filtered out", "zh": "被过滤掉", "es": "se descartan", "tr": "filtrelenir"},
    "контракты": {"en": "contracts", "zh": "合约", "es": "contratos", "tr": "kontratlar"},
    "побора": {"en": "levy", "zh": "抽成", "es": "tasa", "tr": "kesinti"},

    "коротким": {"en": "short", "zh": "短", "es": "corto", "tr": "kısa"},
    "кэшем": {"en": "cache", "zh": "缓存", "es": "caché", "tr": "önbellek"},
    "реальный": {"en": "real", "zh": "真实", "es": "real", "tr": "gerçek"},
    "покупку": {"en": "purchase", "zh": "购买", "es": "compra", "tr": "alım"},
    "круг": {"en": "round trip", "zh": "往返", "es": "ida y vuelta", "tr": "gidiş dönüş"},
    "последняя": {"en": "last", "zh": "最后", "es": "última", "tr": "son"},
    "реальная": {"en": "real", "zh": "真实", "es": "real", "tr": "gerçek"},
    "налога": {"en": "of tax", "zh": "税", "es": "de impuesto", "tr": "vergi"},
    "торгуется": {"en": "is traded", "zh": "交易", "es": "se cotiza", "tr": "işlem görüyor"},
    "внешнем": {"en": "external", "zh": "外部", "es": "externo", "tr": "harici"},
    "используйте": {"en": "use", "zh": "使用", "es": "use", "tr": "kullanın"},
    "рисковано": {"en": "risky", "zh": "风险", "es": "arriesgado", "tr": "riskli"},
    "депозит": {"en": "deposit", "zh": "存款", "es": "depósito", "tr": "depozito"},
    "слить": {"en": "drain", "zh": " сливать", "es": "drenar", "tr": "eritmek"},
    "минуты": {"en": "minutes", "zh": "分钟", "es": "minutos", "tr": "dakikalar"},
    "конкретной": {"en": "specific", "zh": "具体", "es": "concreta", "tr": "belirli"},
    "цели": {"en": "goal", "zh": "目标", "es": "objetivo", "tr": "hedef"},
    "не используйте": {"en": "do not use", "zh": "不要使用", "es": "no lo use", "tr": "kullanmayın"},
    "стр": {"en": "p.", "zh": "页", "es": "p.", "tr": "s."},
    "деплойер": {"en": "deployer", "zh": "部署者", "es": "desplegador", "tr": "dağıtıcı"},
    "деплойера": {"en": "deployer's", "zh": "部署者的", "es": "del desplegador", "tr": "dağıtıcının"},
    "кошелька-деплойера": {"en": "deployer wallet", "zh": "部署者钱包", "es": "cartera del desplegador", "tr": "dağıtıcı cüçdanı"},
    "сигналу": {"en": "signal", "zh": "信号", "es": "señal", "tr": "sinyal"},
    "вход по сигналу": {"en": "entry on signal", "zh": "按信号入场", "es": "entrada por señal", "tr": "sinyalle giriş"},
    "минт": {"en": "mint", "zh": "铸造", "es": "acuñación", "tr": "mint"},
    "снайп деплойера": {"en": "deployer snipe", "zh": "部署者狙击", "es": "snipe del desplegador", "tr": "dağıtıcı snipe"},
    "снайп деплойера не исполнен": {"en": "deployer snipe not executed", "zh": "部署者狙击未执行", "es": "snipe del desplegador no ejecutado", "tr": "dağıtıcı snipe'ı gerçekleşmedi"},
    "минт от кошелька-деплойера, вход по сигналу": {"en": "mint from the deployer wallet, entry on signal", "zh": "来自部署者钱包的铸造，按信号入场", "es": "acuñación desde la cartera del desplegador, entrada por señal", "tr": "dağıtıcı cüzdanından mint, sinyalle giriş"},
    "получить": {"en": "get", "zh": "获取", "es": "obtener", "tr": "almak"},
    "было": {"en": "was", "zh": "曾是", "es": "era", "tr": "idi"},
    "копию": {"en": "copy", "zh": "跟单", "es": "copia", "tr": "kopya"},
    "процентов": {"en": "percent", "zh": "百分比", "es": "por ciento", "tr": "yüzde"},
    "режим": {"en": "mode", "zh": "模式", "es": "modo", "tr": "mod"},
    "нано": {"en": "nano", "zh": "纳", "es": "nano", "tr": "nano"},
    "деплойерам": {"en": "deployers", "zh": "部署者", "es": "deployers", "tr": "deployerlara"},
    "выбранных": {"en": "selected", "zh": "所选", "es": "elegidos", "tr": "seçili"},
    "проверяется": {"en": "checked", "zh": "检查", "es": "se comprueba", "tr": "kontrol edilir"},
    "входом": {"en": "entry", "zh": "入场", "es": "con la entrada", "tr": "girişle"},
    "свежие": {"en": "fresh", "zh": "新", "es": "recién", "tr": "taze"},
    "ты": {"en": "you", "zh": "你", "es": "tú", "tr": "sen"},
    "экрана": {"en": "screen", "zh": "屏幕", "es": "pantalla", "tr": "ekran"},
    "режима": {"en": "modes", "zh": "模式", "es": "modos", "tr": "mod"},
    "который": {"en": "which", "zh": "哪个", "es": "que", "tr": "ki"},
    "деплоит": {"en": "deploys", "zh": "部署", "es": "despliega", "tr": "deploy eder"},
    "выпустит": {"en": "releases", "zh": "发行", "es": "lanza", "tr": "çıkarır"},
    "минут": {"en": "minutes", "zh": "分钟", "es": "minutos", "tr": "dakika"},
    "порога": {"en": "threshold", "zh": "阈值", "es": "umbral", "tr": "eşik"},
    "вердикт": {"en": "verdict", "zh": "判定", "es": "veredicto", "tr": "karar"},
    "деплойера": {"en": "deployer", "zh": "部署者", "es": "del deployer", "tr": "deployer"},
    "публичным": {"en": "public", "zh": "公开", "es": "públicos", "tr": "genel"},
    "быстрый": {"en": "fast", "zh": "快", "es": "rápido", "tr": "hızlı"},
    "отменяет": {"en": "cancels", "zh": "取消", "es": "anula", "tr": "iptal eder"},
    "деплойеры": {"en": "deployers", "zh": "部署者", "es": "deployers", "tr": "deployerlar"},
    "купит": {"en": "will buy", "zh": "会买", "es": "comprará", "tr": "alır"},
    "первую": {"en": "first", "zh": "第一个", "es": "primera", "tr": "ilk"},
    "очередь": {"en": "turn", "zh": "顺序", "es": "turno", "tr": "sıra"},
    "одновременных": {"en": "simultaneous", "zh": "同时", "es": "simultáneas", "tr": "eşzamanlı"},
    "новым": {"en": "new", "zh": "新的", "es": "nuevos", "tr": "yeni"},
    "пулам": {"en": "pools", "zh": "池", "es": "pools", "tr": "poollara"},
    "фильтром": {"en": "filter", "zh": "过滤器", "es": "filtro", "tr": "filtreyle"},
    "глубины": {"en": "depth", "zh": "深度", "es": "profundidad", "tr": "derinlik"},
    "деплойер": {"en": "deployer", "zh": "部署者", "es": "deployer", "tr": "deployer"},
    "налоги": {"en": "taxes", "zh": "税", "es": "impuestos", "tr": "vergiler"},
    "открытой": {"en": "open", "zh": "已开", "es": "abierta", "tr": "açık"},
    "минту": {"en": "mint", "zh": "代币", "es": "mint", "tr": "mint"},
    "минты": {"en": "mints", "zh": "代币", "es": "mints", "tr": "mintler"},
    "кошельков": {"en": "wallets", "zh": "钱包", "es": "carteras", "tr": "cüzdanlar"},
    "история": {"en": "history", "zh": "历史", "es": "historial", "tr": "geçmiş"},
    "соцсети": {"en": "socials", "zh": "社交", "es": "redes", "tr": "sosyal"},
    "держатели": {"en": "holders", "zh": "持有人", "es": "holders", "tr": "holderlar"},
    "открываю": {"en": "opening", "zh": "打开", "es": "abriendo", "tr": "açıyorum"},
    "свечам": {"en": "candles", "zh": "K线", "es": "velas", "tr": "mumlar"},
    "держу": {"en": "holding", "zh": "持有", "es": "mantengo", "tr": "tutuyorum"},
    "холдеры": {"en": "holders", "zh": "持有人", "es": "holders", "tr": "holderlar"},
    "держим": {"en": "holding", "zh": "持有中", "es": "manteniendo", "tr": "tutuyoruz"},
    "сидим": {"en": "sitting", "zh": "坐着", "es": "sentados", "tr": "oturuyoruz"},
    "смонтировался": {"en": "mounted", "zh": "已挂载", "es": "montado", "tr": "basıldı"},
    "код": {"en": "code", "zh": "代码", "es": "código", "tr": "kod"},
    "активна": {"en": "active", "zh": "可用", "es": "activa", "tr": "aktif"},
    "сохранён": {"en": "kept", "zh": "已保留", "es": "guardado", "tr": "saklandı"},
    "торговля": {"en": "trading", "zh": "交易", "es": "el trading", "tr": "işlem"},
    "идёт": {"en": "goes", "zh": "进行", "es": "va", "tr": "gider"},
    "паузе": {"en": "pause", "zh": "暂停", "es": "pausa", "tr": "duraklama"},
    "вся": {"en": "all", "zh": "全部", "es": "toda", "tr": "tüm"},
    "своп": {"en": "swap", "zh": "兑换", "es": "swap", "tr": "takas"},
    "ушёл": {"en": "left", "zh": "已发出", "es": "salió", "tr": "gitti"},
    "вырос": {"en": "grew", "zh": "增长", "es": "creció", "tr": "arttı"},
    "жетоны": {"en": "jettons", "zh": "代币", "es": "jettons", "tr": "jettonlar"},
"обновлено": {"en": "updated", "zh": "已更新", "es": "actualizado", "tr": "güncellendi"},
"низ": {"en": "low", "zh": "低", "es": "mínimo", "tr": "dip"},
"верх": {"en": "high", "zh": "高", "es": "máximo", "tr": "zirve"},
"безубыток": {"en": "break-even", "zh": "保本", "es": "punto de equilibrio", "tr": "başabaş"},
"портфеля": {"en": "portfolio", "zh": "投资组合", "es": "cartera", "tr": "portföy"},
"кап": {"en": "cap", "zh": "市值", "es": "cap", "tr": "kap"},
"плюсе": {"en": "in profit", "zh": "盈利", "es": "en ganancia", "tr": "kârda"},
"минусе": {"en": "in loss", "zh": "亏损", "es": "en pérdida", "tr": "zararda"},
"торгуй": {"en": "trade", "zh": "交易", "es": "opera", "tr": "işlem yap"},
"комиссий": {"en": "fees", "zh": "手续费", "es": "comisiones", "tr": "komisyon"},
"закрытых": {"en": "closed", "zh": "已关闭", "es": "cerradas", "tr": "kapatılmış"},
"плюс": {"en": "win", "zh": "盈", "es": "ganadas", "tr": "kâr"},
"минус": {"en": "loss", "zh": "亏", "es": "perdidas", "tr": "zarar"},
"получено": {"en": "received", "zh": "已收到", "es": "recibido", "tr": "alındı"},
"холдеров": {"en": "holders", "zh": "持有者", "es": "holders", "tr": "holder"},
"усреднится": {"en": "will average", "zh": "将平均", "es": "promediará", "tr": "ortalanacak"},
"минимум": {"en": "minimum", "zh": "最低", "es": "mínimo", "tr": "minimum"},
"найдена": {"en": "found", "zh": "找到", "es": "encontrada", "tr": "bulundu"},
"мин": {"en": "min", "zh": "分钟", "es": "min", "tr": "dk"},
"докупка": {"en": "top-up", "zh": "加仓", "es": "recarga", "tr": "ekleme"},
"усредняет": {"en": "averages", "zh": "平均", "es": "promedia", "tr": "ortalar"},
"докупить": {"en": "Top up", "zh": "加仓", "es": "Recargar", "tr": "Ekle"},
"модель": {"en": "model", "zh": "模型", "es": "modelo", "tr": "model"},
"сохранена": {"en": "saved", "zh": "已保存", "es": "guardado", "tr": "kaydedildi"},
"ротации": {"en": "in rotation", "zh": "轮换中", "es": "en rotación", "tr": "rotasyonda"},
"открыта": {"en": "open", "zh": "持仓中", "es": "abierta", "tr": "açık"},
"позиция открыта": {"en": "position open", "zh": "持仓中", "es": "posición abierta", "tr": "pozisyon açık"},
"модель сохранена, в ротации": {"en": "model saved, in rotation", "zh": "模型已保存，轮换中", "es": "modelo guardado, en rotación", "tr": "model kaydedildi, rotasyonda"},
"жетоны не пришли, ton вернулся рефандом": {"en": "tokens did not arrive, TON was refunded", "zh": "代币未到账，TON 已退回", "es": "los tokens no llegaron, TON fue reembolsado", "tr": "token gelmedi, TON iade edildi"},
"нет вольта для жетона": {"en": "no vault for the jetton", "zh": "没有该代币的保管库", "es": "no hay bóveda para el jetón", "tr": "jeton için kasa yok"},
"вольта": {"en": "vault", "zh": "保管库", "es": "bóveda", "tr": "kasa"},
"ton не пришёл от продажи dedust": {"en": "TON did not arrive from the dedust sale", "zh": "DeDust 卖出未收到 TON", "es": "el TON no llegó de la venta en dedust", "tr": "dedust satışından TON gelmedi"},
"читаются": {"en": "are read", "zh": "可读取", "es": "se leen", "tr": "okunuyor"},
"dedust: резервы не читаются (%s / %s)": {"en": "dedust: reserves not read (%s / %s)", "zh": "dedust：储备读取失败（%s / %s）", "es": "dedust: reservas no leídas (%s / %s)", "tr": "dedust: rezervler okunamadı (%s / %s)"},
    "cannot apply external message to current state": {"en": "cannot apply external message to current state", "zh": "无法把外部消息应用到当前状态", "es": "no se puede aplicar el mensaje externo al estado actual", "tr": "harici mesaj mevcut duruma uygulanamıyor"},
    "связи": {"en": "connection", "zh": "连接", "es": "conexión", "tr": "bağlantı"},
    "связи": {"en": "connection", "zh": "连接", "es": "conexión", "tr": "bağlantı"},
    "привёл": {"en": "referred", "zh": "推荐", "es": "trajo", "tr": "getirdi"},
    "неизвестен": {"en": "unknown", "zh": "未知", "es": "desconocido", "tr": "bilinmiyor"},
    "приход": {"en": "IN", "zh": "入账", "es": "ENTRADA", "tr": "GİRİŞ"},
    "уход": {"en": "OUT", "zh": "出账", "es": "SALIDA", "tr": "ÇIKIŞ"},
    "больше": {"en": "more", "zh": "更多", "es": "más", "tr": "daha fazla"},
    "разборов": {"en": "breakdowns", "zh": "分析", "es": "análisis", "tr": "analizler"},
    "сигналов": {"en": "signals", "zh": "信号", "es": "señales", "tr": "sinyaller"},
    "ищи": {"en": "search", "zh": "搜索", "es": "busca", "tr": "ara"},
    "тг": {"en": "tg", "zh": "电报", "es": "tg", "tr": "tg"},
    "телеграм": {"en": "telegram", "zh": "电报", "es": "telegram", "tr": "telegram"},
    "владелец": {"en": "owner", "zh": "所有者", "es": "dueño", "tr": "sahip"},
    "владельца": {"en": "owner", "zh": "所有者", "es": "dueño", "tr": "sahibin"},
    "балансу": {"en": "balance", "zh": "余额", "es": "saldo", "tr": "bakiyeye"},
    "балансов": {"en": "balances", "zh": "余额", "es": "saldos", "tr": "bakiye"},
    "балансом": {"en": "balance", "zh": "余额", "es": "saldo", "tr": "bakiye"},
    "кошельков": {"en": "wallets", "zh": "钱包", "es": "billeteras", "tr": "cüzdan"},
    "скажи": {"en": "say", "zh": "说", "es": "di", "tr": "söyle"},
    "цифры": {"en": "numbers", "zh": "数字", "es": "cifras", "tr": "sayılar"},
    "цену": {"en": "price", "zh": "价格", "es": "precio", "tr": "fiyat"},
    "монеты": {"en": "coins", "zh": "代币", "es": "monedas", "tr": "coinler"},
    "другой": {"en": "other", "zh": "其他", "es": "otra", "tr": "başka"},
    "только": {"en": "only", "zh": "只", "es": "solo", "tr": "sadece"},
    "прямо": {"en": "straight", "zh": "直接", "es": "directo", "tr": "doğrudan"},
    "подставляй": {"en": "substitute", "zh": "代入", "es": "sustituyas", "tr": "koyma"},
    "если": {"en": "if", "zh": "如果", "es": "si", "tr": "eğer"},
    "про": {"en": "about", "zh": "关于", "es": "sobre", "tr": "hakkında"},
    "а": {"en": "and", "zh": "而", "es": "y", "tr": "ama"},
    "блоке": {"en": "block", "zh": "区块", "es": "bloque", "tr": "blok"},
    "паре": {"en": "pair", "zh": "交易对", "es": "par", "tr": "parite"},
    "правила": {"en": "rules", "zh": "规则", "es": "reglas", "tr": "kurallar"},
    "данных": {"en": "data", "zh": "数据", "es": "datos", "tr": "veri"},
    "опирайся": {"en": "rely", "zh": "依据", "es": "básate", "tr": "dayan"},
    "блок": {"en": "block", "zh": "区块", "es": "bloque", "tr": "blok"},
    "монету": {"en": "token", "zh": "代币", "es": "token", "tr": "token"},
    "её": {"en": "its", "zh": "它的", "es": "sus", "tr": "onun"},
    "прямо": {"en": "straight", "zh": "直接", "es": "directo", "tr": "doğrudan"},
    "подставляй": {"en": "substitute", "zh": "代入", "es": "sustituyas", "tr": "koyma"},
    "выдумывай": {"en": "invent", "zh": "编造", "es": "inventes", "tr": "uydurma"},
    "проценты": {"en": "percentages", "zh": "百分比", "es": "porcentajes", "tr": "yüzdeler"},
    "капитализацию": {"en": "market cap", "zh": "市值", "es": "capitalización", "tr": "piyasa değeri"},
    "вопрос": {"en": "question", "zh": "问题", "es": "pregunta", "tr": "soru"},
    "данные": {"en": "data", "zh": "数据", "es": "datos", "tr": "veri"},
    "открыть": {"en": "open", "zh": "打开", "es": "abrir", "tr": "aç"},
    "админку": {"en": "admin panel", "zh": "管理面板", "es": "panel", "tr": "paneli"},
    "боту": {"en": "the bot", "zh": "机器人", "es": "al bot", "tr": "bota"},
    "тебе": {"en": "to you", "zh": "给你", "es": "a ti", "tr": "sana"},
    "выдали": {"en": "granted", "zh": "授予", "es": "otorgaron", "tr": "verildi"},
    "доступ": {"en": "access", "zh": "访问", "es": "acceso", "tr": "erişim"},
    "открывай": {"en": "open", "zh": "打开", "es": "abre", "tr": "aç"},
    "командой": {"en": "with the command", "zh": "用命令", "es": "con el comando", "tr": "komutla"},
    "кнопкой": {"en": "with the button", "zh": "用按钮", "es": "con el botón", "tr": "düğmeyle"},
    "ниже": {"en": "below", "zh": "下方", "es": "abajo", "tr": "aşağıda"},
    "выдана": {"en": "granted", "zh": "已授予", "es": "otorgada", "tr": "verildi"},
    "уведомление": {"en": "notification", "zh": "通知", "es": "notificación", "tr": "bildirim"},
    "доставлено": {"en": "delivered", "zh": "已送达", "es": "entregada", "tr": "iletildi"},
    "дошло": {"en": "got through", "zh": "送达", "es": "llegó", "tr": "ulaştı"},
    "пусть": {"en": "let them", "zh": "让他", "es": "que", "tr": "bırak"},
    "напишет": {"en": "write", "zh": "写", "es": "escriba", "tr": "yazsın"},
    "уже": {"en": "already", "zh": "已经", "es": "ya", "tr": "zaten"},
    "админке": {"en": "admin panel", "zh": "管理面板", "es": "panel", "tr": "panele"},
    "админ": {"en": "admin", "zh": "管理员", "es": "admin", "tr": "yönetici"},
    "владелец": {"en": "owner", "zh": "所有者", "es": "dueño", "tr": "sahip"},
    "забрать": {"en": "take away", "zh": "收回", "es": "quitar", "tr": "al"},
    "выдать": {"en": "grant", "zh": "授予", "es": "otorgar", "tr": "ver"},
    "подтвердилось": {"en": "confirmed", "zh": "已确认", "es": "confirmado", "tr": "onaylandı"},
    "останется": {"en": "stays", "zh": "留下", "es": "queda", "tr": "kalır"},
    "закроется": {"en": "closes", "zh": "将关闭", "es": "se cierra", "tr": "kapanır"},
    "вернуть": {"en": "return", "zh": "返回", "es": "devolver", "tr": "geri döndür"},
    "его": {"en": "it", "zh": "它", "es": "lo", "tr": "onu"},
    "пополнением": {"en": "by topping up", "zh": "通过充值", "es": "recargando", "tr": "yükleyerek"},
    "кошельков": {"en": "wallets", "zh": "钱包", "es": "billeteras", "tr": "cüzdan"},
    "отправлено": {"en": "sent", "zh": "已发送", "es": "enviado", "tr": "gönderildi"},
    "токенов": {"en": "tokens", "zh": "代币", "es": "tokens", "tr": "token"},
    "ошибок": {"en": "errors", "zh": "错误", "es": "errores", "tr": "hata"},
    "доступно": {"en": "available", "zh": "可用", "es": "disponible", "tr": "mevcut"},
    "резерв": {"en": "reserve", "zh": "预留", "es": "reserva", "tr": "rezerv"},
    "пыль": {"en": "dust", "zh": "粉尘", "es": "polvo", "tr": "toz"},
    "закрылись": {"en": "got closed", "zh": "被关闭", "es": "se cerraron", "tr": "kapanmasın"},
    "на": {"en": "to", "zh": "到", "es": "a", "tr": "e"},
    "вывод": {"en": "withdraw", "zh": "转出", "es": "retiro", "tr": "çekim"},
    "боте": {"en": "bot", "zh": "机器人", "es": "bot", "tr": "bottaki"},
    "в": {"en": "in", "zh": "在", "es": "en", "tr": "içinde"},
    "после": {"en": "after", "zh": "之后", "es": "después", "tr": "sonra"},
    "ключу": {"en": "key", "zh": "密钥", "es": "clave", "tr": "anahtara"},
    "бот": {"en": "bot", "zh": "机器人", "es": "bot", "tr": "bot"},
    "ключ": {"en": "key", "zh": "密钥", "es": "clave", "tr": "anahtar"},
    "формат": {"en": "format", "zh": "格式", "es": "formato", "tr": "biçim"},
    "импортируется": {"en": "imports", "zh": "可导入", "es": "se importa", "tr": "içe aktarılır"},
    "тап": {"en": "tap", "zh": "点击", "es": "toca", "tr": "dokun"},
    "копирование": {"en": "to copy", "zh": "复制", "es": "para copiar", "tr": "kopyalama"},
    "приватный": {"en": "private", "zh": "私钥", "es": "privada", "tr": "gizli"},
    "сброс": {"en": "sweep", "zh": "清空", "es": "barrido", "tr": "süpürme"},
    "всего": {"en": "total", "zh": "总计", "es": "total", "tr": "toplam"},
    "один": {"en": "one", "zh": "一个", "es": "uno", "tr": "tek"},
    "кошелёк": {"en": "wallet", "zh": "钱包", "es": "billetera", "tr": "cüzdan"},
    "куда": {"en": "destination", "zh": "目标", "es": "destino", "tr": "hedef"},
    "кошей": {"en": "wallets", "zh": "钱包", "es": "billeteras", "tr": "cüzdanlar"},
    "база": {"en": "main", "zh": "主库", "es": "base", "tr": "ana"},
    "нажатия": {"en": "click", "zh": "点击", "es": "pulsación", "tr": "tıklama"},
    "продаст": {"en": "sells", "zh": "卖出", "es": "vende", "tr": "satar"},
    "каждом": {"en": "each", "zh": "每个", "es": "cada", "tr": "her"},
    "кошельке": {"en": "wallet", "zh": "钱包", "es": "billetera", "tr": "cüzdanda"},
    "выведет": {"en": "withdraws", "zh": "转出", "es": "retira", "tr": "çeker"},
    "выше": {"en": "above", "zh": "上方", "es": "arriba", "tr": "yukarıda"},
    "оставит": {"en": "leaves", "zh": "留下", "es": "deja", "tr": "bırakır"},
    "лампортов": {"en": "lamports", "zh": "lamports", "es": "lamports", "tr": "lamport"},
    "чтобы": {"en": "so that", "zh": "以便", "es": "para que", "tr": "diye"},
    "закрылся": {"en": "gets closed", "zh": "被关闭", "es": "se cierre", "tr": "kapanmasın"},
    "спишутся": {"en": "are charged", "zh": "扣除", "es": "se cobran", "tr": "düşülür"},
    "процесс": {"en": "process", "zh": "过程", "es": "proceso", "tr": "süreç"},
    "отменяется": {"en": "cannot be cancelled", "zh": "无法取消", "es": "no se cancela", "tr": "iptal edilemez"},
    "дождись": {"en": "wait for", "zh": "等待", "es": "espera", "tr": "bekle"},
    "отчёта": {"en": "the report", "zh": "报告", "es": "el informe", "tr": "raporu"},
    "сменить": {"en": "change", "zh": "更换", "es": "cambiar", "tr": "değiştir"},
    "привязали": {"en": "linked", "zh": "已绑定", "es": "vincularon", "tr": "bağladı"},
    "кошелька": {"en": "wallet", "zh": "钱包", "es": "billetera", "tr": "cüzdan"},
    "нет": {"en": "none", "zh": "无", "es": "ninguno", "tr": "yok"},
    "регистрации": {"en": "signups", "zh": "注册", "es": "registros", "tr": "kayıt"},
    "сутки": {"en": "24h", "zh": "24小时", "es": "24h", "tr": "24sa"},
    "карточек": {"en": "cards", "zh": "卡片", "es": "tarjetas", "tr": "kart"},
    "создано": {"en": "created", "zh": "已创建", "es": "creadas", "tr": "oluşturuldu"},
    "активные": {"en": "active", "zh": "活跃", "es": "activas", "tr": "aktif"},
    "удалённые": {"en": "deleted", "zh": "已删除", "es": "eliminadas", "tr": "silinmiş"},
    "сохранён": {"en": "saved", "zh": "已保存", "es": "guardado", "tr": "kayıtlı"},
    "баланс": {"en": "balance", "zh": "余额", "es": "saldo", "tr": "bakiye"},
    "всем": {"en": "all", "zh": "所有", "es": "todos", "tr": "tüm"},
    "кошам": {"en": "wallets", "zh": "钱包", "es": "billeteras", "tr": "cüzdanlar"},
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
 "en": "Describe the issue in one message — it goes to moderators.",
 "ru": "Опиши проблему одним сообщением — оно уйдёт модераторам.",
 "zh": "用一条消息描述问题——它会发送给版主。",
 "es": "Describe el problema en un mensaje — se envía a los moderadores.",
 "tr": "Sorunu tek mesajda anlat — moderatörlere gider."},
"one tap in, stop out": {
 "en": "One tap in, stop out",
 "ru": "Один тап — вход, стоп — выход",
 "zh": "一键入场，止损出场",
 "es": "Un toque dentro, stop fuera",
 "tr": "Tek dokunuş giriş, stop çıkış"},
}

PAIRS = [('при таком минусе за сутки новые входы встанут. Открытые позиции сами не закроются — их ведут стоп-лосс и тейк', {'en': 'at this daily loss new entries stop. Open positions stay open — stop loss and take profit manage them', 'zh': '日亏损达到此值后停止新开仓。持仓不会自动平掉——由止损和止盈管理', 'es': 'con esta pérdida diaria se paran las entradas. Las posiciones siguen abiertas — las gestionan stop loss y take profit', 'tr': 'bu günlük zararda yeni girişler durur. Açık pozisyonlar kapanmaz — onları stop loss ve kâr al yönetir'}), ('закроет позицию, когда просадка дойдёт до этой отметки — страховка от слива в ноль', {'en': 'closes the position when the drawdown hits this mark — insurance against a full dump', 'zh': '回撤达到该值时平仓——防止归零的保险', 'es': 'cierra la posición cuando la caída llegue a esta marca — seguro contra el desplome total', 'tr': 'düşüş bu seviyeye gelince pozisyonu kapatır — sıfırlanmaya karşı sigorta'}), ('закроет на росте и заберёт профит без тебя', {'en': 'closes on the way up and takes profit without you', 'zh': '上涨时平仓，替你锁定利润', 'es': 'cierra en subida y toma la ganancia sin ti', 'tr': 'yükselişte kapatır ve kârı senin yerine alır'}), ('потолок на одну покупку — больше бот не спишет', {'en': "cap per single buy — the bot won't charge more", 'zh': '单笔买入上限——不会扣更多', 'es': 'tope por compra — el bot no cobrará más', 'tr': 'tek alım tavanı — bot fazlasını çekmez'}), ('сколько всего sol можно вложить за сутки', {'en': 'how much SOL can be put in per day in total', 'zh': '每天最多可投入的 SOL 总量', 'es': 'cuánto SOL se puede invertir al día en total', 'tr': 'günde toplam ne kadar SOL konabilir'}), ('допуск по цене: мало — сделка не пройдёт, много — зайдёшь дорого', {'en': 'price tolerance: too low — the trade fails, too high — you enter expensive', 'zh': '价格容差：太低成交不了，太高会买贵', 'es': 'tolerancia de precio: baja — no se ejecuta, alta — entras caro', 'tr': 'fiyat toleransı: az — işlem geçmez, çok — pahalı girersin'}), ('допуск по цене при исполнении', {'en': 'price tolerance on execution', 'zh': '成交时的价格容差', 'es': 'tolerancia de precio al ejecutar', 'tr': 'uygulamada fiyat toleransı'}), ('стоп ползёт за ценой вверх и фиксирует профит на развороте', {'en': 'the stop creeps up with price and locks profit on a reversal', 'zh': '止损随价格上涨而上移，反转时锁定利润', 'es': 'el stop sube con el precio y fija ganancia al girar', 'tr': 'stop fiyatla yukarı kayar ve dönüşte kârı kilitler'}), ('стоп стоит на месте', {'en': 'the stop stays put', 'zh': '止损固定不动', 'es': 'el stop se queda fijo', 'tr': 'stop yerinde durur'}), ('потолок одной покупки — больше этого размера бот не спишет ни при каких условиях', {'en': 'cap for one buy — the bot never charges more than this', 'zh': '单笔买入上限——任何情况下都不会扣更多', 'es': 'tope por compra — el bot nunca cobra más', 'tr': 'tek alım tavanı — bot asla fazlasını çekmez'}), ('сколько всего sol можно вложить за сутки по всем сделкам', {'en': 'how much SOL can be put in per day across all trades', 'zh': '每天所有交易最多可投入的 SOL', 'es': 'cuánto SOL se puede invertir al día en todas las operaciones', 'tr': 'günde tüm işlemlerde toplam ne kadar SOL konabilir'}), ('при каком минусе за сутки новые входы встанут. Открытые позиции останутся открытыми — их закроют стоп-лосс и тейк-профит, но новые сделки бот остановит до следующего дня', {'en': 'at what daily loss new entries stop. Open positions stay open — stop loss and take profit close them, but new trades pause until tomorrow', 'zh': '日亏损达到多少后停止新开仓。持仓保持打开——由止损和止盈平掉，但新交易暂停到明天', 'es': 'con qué pérdida diaria se paran las entradas. Las posiciones siguen abiertas — las cierran stop loss y take profit, pero no habrá nuevas hasta mañana', 'tr': 'hangi günlük zararda yeni girişler durur. Açık pozisyonlar açık kalır — stop loss ve kâr al kapatır, ama yeni işlem yok yarına kadar'}), ('бот перезапускался и подзабыл, о каком токене речь.', {'en': 'The bot restarted and forgot which token this was.', 'zh': '机器人重启过，忘了是哪个代币。', 'es': 'El bot se reinició y olvidó de qué token se trataba.', 'tr': 'Bot yeniden başladı ve hangi tokendan bahsedildiğini unuttu.'}), ('скинь адрес токена ещё раз — соберу свежую карту с графиком, цифрами и кнопками.', {'en': "Send the token address again — I'll build a fresh card with chart, numbers and buttons.", 'zh': '再发一次代币地址——我会重建带图表、数据和按钮的新卡片。', 'es': 'Envía la dirección del token otra vez — haré una tarjeta nueva con gráfico, datos y botones.', 'tr': 'Token adresini tekrar gönder — grafik, veriler ve butonlarla yeni kart hazırlayayım.'}), ('разбираю вход, риск и выход по свежим данным токена: цена, ликвидность, капитализация, динамика 1ч/6ч/24ч.', {'en': 'I read entry, risk and exit from fresh token data: price, liquidity, market cap, 1h/6h/24h moves.', 'zh': '我用最新代币数据判断入场、风险和出场：价格、流动性、市值、1/6/24 小时变化。', 'es': 'Analizo entrada, riesgo y salida con datos frescos: precio, liquidez, capitalización y cambios 1h/6h/24h.', 'tr': 'Giriş, risk ve çıkışı taze verilerle okurum: fiyat, likidite, piyasa değeri, 1s/6s/24s hareketler.'}), ('пиши вопрос прямо в чат — можно подряд, без кнопок.', {'en': 'Just type your question in chat — one after another, no buttons needed.', 'zh': '直接在聊天里写问题——可以连着问，无需按钮。', 'es': 'Escribe tu pregunta en el chat — una tras otra, sin botones.', 'tr': 'Sorunu doğrudan sohbete yaz — üst üste, butonsuz.'}), ('этот адрес из другого блокчейна. работаю в сети solana — пришли адрес токена solana или ссылку pump.fun.', {'en': 'This address is from another chain. I work on Solana — send a Solana token address or a pump.fun link.', 'zh': '这个地址来自其他链。我只在 Solana 上工作——请发 Solana 代币地址或 pump.fun 链接。', 'es': 'Esta dirección es de otra red. Trabajo en Solana — envía una dirección de Solana o un enlace de pump.fun.', 'tr': "Bu adres başka bir ağdan. Solana'da çalışıyorum — Solana adresi ya da pump.fun linki gönder."}), ('как отличить: адрес solana — 32–44 символа, без 0x.', {'en': 'How to tell: a Solana address is 32–44 chars, no 0x.', 'zh': '如何区分：Solana 地址为 32–44 个字符，没有 0x。', 'es': 'Cómo distinguir: una dirección Solana tiene 32–44 caracteres, sin 0x.', 'tr': 'Nasıl ayırt edilir: Solana adresi 32–44 karakterdir, 0x yoktur.'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('1% с продажи, при покупке 0.', {'en': '1% on sells, 0 on buys.', 'zh': '卖出 1%，买入 0。', 'es': '1% al vender, 0 al comprar.', 'tr': 'Satışta %1, alımda 0.'}), ('20 запросов в день закончились. Счётчик обнулится завтра.', {'en': 'The 20 daily requests are used up. The counter resets tomorrow.', 'zh': '每日 20 次已用完，明天重置。', 'es': 'Se agotaron las 20 peticiones diarias. Se reinicia mañana.', 'tr': 'Günlük 20 istek bitti. Yarın sıfırlanır.'}), ('25 / 50 / 100% или своей долей — по рынку, либо автоматически: стоп-лосс и тейк-профит', {'en': '25 / 50 / 100% or a custom share — at market, or automatically: stop loss and take profit', 'zh': '25 / 50 / 100% 或自定义比例——市价，或自动：止损和止盈', 'es': '25 / 50 / 100% o parte custom — a mercado, o automático: stop loss y take profit', 'tr': '25 / 50 / 100% ya da özel pay — piyasadan ya da otomatik: stop loss ve kâr al'}), ('5 тестовых запросов закончились, они не обновляются.', {'en': "The 5 test requests are used up and don't reset.", 'zh': '5 次测试请求已用完，不会重置。', 'es': 'Las 5 peticiones de prueba se agotaron y no se renuevan.', 'tr': '5 deneme isteği bitti, yenilenmiyor.'}), ('<b>19 премиум-эмодзи</b> одним сообщением по порядку:', {'en': '<b>19 premium emoji</b> in one message, in order:', 'zh': '按顺序一条消息发 <b>19 个高级表情</b>：', 'es': '<b>19 emoji premium</b> en un mensaje, en orden:', 'tr': 'Tek mesajda sırayla <b>19 premium emoji</b>:'}), ('<b>1–5%</b> спокойный рынок · <b>10–20%</b> обычный · <b>50%</b> запуск и паника', {'en': '<b>1–5%</b> calm market · <b>10–20%</b> normal · <b>50%</b> launch and panic', 'zh': '<b>1–5%</b> 平静 · <b>10–20%</b> 正常 · <b>50%</b> 上线和恐慌', 'es': '<b>1–5%</b> mercado calmado · <b>10–20%</b> normal · <b>50%</b> lanzamiento y pánico', 'tr': '<b>1–5%</b> sakin · <b>10–20%</b> normal · <b>50%</b> lansman ve panik'}), ('<b>3.</b> Верну тебя ровно на тот экран, где ты остановился', {'en': "<b>3.</b> I'll bring you back to the exact screen where you stopped", 'zh': '<b>3.</b> 会把你带回原来的界面', 'es': '<b>3.</b> Te devuelvo a la pantalla donde estabas', 'tr': '<b>3.</b> Seni kaldığın ekrana geri getiririm'}), ('<b>Без кошелька доступно:</b> поиск, карты, графики, сигналы, ордера, снайпы — смотри и выбирай спокойно', {'en': '<b>Available without a wallet:</b> search, cards, charts, alerts, orders, snipes — look around calmly', 'zh': '<b>无需钱包可用：</b>搜索、卡片、图表、信号、挂单、狙击——慢慢挑', 'es': '<b>Disponible sin cartera:</b> búsqueda, tarjetas, gráficos, alertas, órdenes, snipes — mira con calma', 'tr': '<b>Cüzdansız erişilebilir:</b> arama, kartlar, grafikler, alarmlar, emirler, snipelar — sakince bak'}), ('<b>Без кошелька торговля недоступна</b> — привяжи его кнопкой ниже', {'en': '<b>Trading needs a wallet</b> — connect it with the button below', 'zh': '<b>没有钱包无法交易</b>——用下面的按钮连接', 'es': '<b>Operar necesita cartera</b> — conéctala con el botón de abajo', 'tr': '<b>İşlem için cüzdan gerek</b> — aşağıdaki butonla bağla'}), ('<b>Деньги</b>', {'en': '<b>Money</b>', 'zh': '<b>资金</b>', 'es': '<b>Dinero</b>', 'tr': '<b>Para</b>'}), ('<b>Для сделок нужен кошелёк</b> — покупка, продажа, перевод и позиции попросят привязку', {'en': '<b>Trades need a wallet</b> — buy, sell, transfer and positions will ask for it', 'zh': '<b>交易需要钱包</b>——买入、卖出、转账和持仓都会要求连接', 'es': '<b>Operar necesita cartera</b> — comprar, vender, transferir y posiciones la pedirán', 'tr': '<b>İşlem için cüzdan gerek</b> — al, sat, transfer ve pozisyonlar ister'}), ('<b>Карта токена</b>', {'en': '<b>Token card</b>', 'zh': '<b>代币卡片</b>', 'es': '<b>Tarjeta del token</b>', 'tr': '<b>Token kartı</b>'}), ('<b>Подключение в три шага:</b>', {'en': '<b>Connect in three steps:</b>', 'zh': '<b>三步连接：</b>', 'es': '<b>Conectar en tres pasos:</b>', 'tr': '<b>Üç adımda bağla:</b>'}), ('<b>Подключение</b>', {'en': '<b>Connection</b>', 'zh': '<b>连接</b>', 'es': '<b>Conexión</b>', 'tr': '<b>Bağlantı</b>'}), ('<b>Свои премиум-эмодзи</b>', {'en': '<b>Your premium emoji</b>', 'zh': '<b>自定义高级表情</b>', 'es': '<b>Tus emoji premium</b>', 'tr': '<b>Kendi premium emojilerin</b>'}), ('<i>20 запросов в день, счётчик обнуляется каждые сутки.</i>', {'en': '<i>20 requests a day, the counter resets daily.</i>', 'zh': '<i>每天 20 次，每日重置。</i>', 'es': '<i>20 peticiones al día, el contador se reinicia a diario.</i>', 'tr': '<i>Günde 20 istek, sayaç her gün sıfırlanır.</i>'}), ('<i>5 тестовых запросов в гостевом режиме, они не обновляются.', {'en': "<i>5 test requests in guest mode, they don't reset.", 'zh': '<i>访客模式 5 次测试请求，不会重置。', 'es': '<i>5 peticiones de prueba en modo invitado, no se renuevan.', 'tr': '<i>Misafir modda 5 deneme isteği, yenilenmez.'}), ('<i>Бот слушает свежие минты и покупает сам, если минт проходит фильтры', {'en': '<i>The bot listens for fresh mints and buys by itself if a mint passes the filters', 'zh': '<i>机器人监听新铸币，通过筛选即自动买入', 'es': '<i>El bot escucha mints nuevos y compra solo si pasan los filtros', 'tr': '<i>Bot taze mintleri dinler ve filtreleri geçerse kendi alır'}), ('<i>Всё равно покупаем?</i>', {'en': '<i>Buy anyway?</i>', 'zh': '<i>仍然买入？</i>', 'es': '<i>¿Comprar igual?</i>', 'tr': '<i>Yine de al?</i>'}), ('<i>Вывод идёт с выбранного кошелька, комиссию сети платит он же.</i>', {'en': '<i>Withdrawal goes from the selected wallet, it pays the network fee too.</i>', 'zh': '<i>从所选钱包提现，网络费也由它支付。</i>', 'es': '<i>El retiro sale de la cartera elegida, ella paga la comisión de red.</i>', 'tr': '<i>Çekim seçili cüzdandan gider, ağ ücretini o öder.</i>'}), ('<i>Держи в рамках лимита на сделку.</i>', {'en': '<i>Keep it within the per-trade limit.</i>', 'zh': '<i>保持在单笔限额内。</i>', 'es': '<i>Manténlo dentro del límite por operación.</i>', 'tr': '<i>İşlem limiti içinde tut.</i>'}), ('<i>Ищи трейдеров в профилях на DexScreener. Проверь, что он реально', {'en': '<i>Find traders in DexScreener profiles. Check that they actually', 'zh': '<i>在 DexScreener 资料里找交易者，确认他确实', 'es': '<i>Busca traders en perfiles de DexScreener. Comprueba que de verdad', 'tr': '<i>DexScreener profillerinde trader ara. Gerçekten'}), ('<i>Как отличить: адрес Solana — 32–44 символа, без <code>0x</code>.</i>', {'en': '<i>How to tell: a Solana address is 32–44 chars, no <code>0x</code>.</i>', 'zh': '<i>如何区分：Solana 地址 32–44 字符，无 <code>0x</code>。</i>', 'es': '<i>Cómo distinguir: una dirección Solana tiene 32–44 caracteres, sin <code>0x</code>.</i>', 'tr': '<i>Nasıl ayırt edilir: Solana adresi 32–44 karakter, <code>0x</code> yok.</i>'}), ('<i>Копитрейдинг копирует чужой кошелёк, Снайпы ловят свежие минты', {'en': '<i>Copytrading copies another wallet, Snipes catch fresh mints', 'zh': '<i>跟单复制他人钱包，狙击抓新铸币', 'es': '<i>Copytrading copia otra cartera, Snipes atrapa mints nuevos', 'tr': '<i>Kopya başka cüzdanı kopyalar, Snipes taze mintleri yakalar'}), ('<i>Нужен Telegram Premium у владельца бота.</i>', {'en': '<i>The bot owner needs Telegram Premium.</i>', 'zh': '<i>机器人主人需要 Telegram Premium。</i>', 'es': '<i>El dueño del bot necesita Telegram Premium.</i>', 'tr': '<i>Bot sahibinde Telegram Premium olmalı.</i>'}), ('<i>Покупка в два тапа, продажа по 25/50/100%, закрытие — из позиций.</i>', {'en': '<i>Buy in two taps, sell 25/50/100%, close from positions.</i>', 'zh': '<i>两步买入，按 25/50/100% 卖出，从持仓平仓。</i>', 'es': '<i>Compra en dos toques, vende 25/50/100%, cierra desde posiciones.</i>', 'tr': '<i>İki dokunuşta al, %25/50/100 sat, pozisyonlardan kapat.</i>'}), ('<i>Пополни кошелёк и повтори.</i>', {'en': '<i>Top up the wallet and retry.</i>', 'zh': '<i>充值后重试。</i>', 'es': '<i>Recarga la cartera y reintenta.</i>', 'tr': '<i>Cüzdanı doldur ve tekrar dene.</i>'}), ('<i>Фильтр — это глубина пула: ниже $5K двигаешь цену сам, выше $50K уже поздно.', {'en': "<i>The filter is pool depth: below $5K you move the price yourself, above $50K it's late.", 'zh': '<i>筛选是池子深度：低于 $5K 自己推价，高于 $50K 就晚了。', 'es': '<i>El filtro es la profundidad del pool: bajo $5K mueves el precio tú, sobre $50K ya es tarde.</i>', 'tr': '<i>Filtre havuz derinliği: $5K altında fiyatı sen oynatırsın, $50K üstünde geç.</i>'}), ('<i>Фраза шифруется, сообщение с ней сразу удаляется.', {'en': '<i>The phrase is encrypted and the message is deleted right away.', 'zh': '<i>助记词加密，消息立即删除。', 'es': '<i>La frase se cifra y el mensaje se borra al instante.</i>', 'tr': '<i>Cümle şifrelenir, mesaj hemen silinir.</i>'}), ('<i>Частые причины: мало SOL на ренту, проскальзывание, маршрут развалился.', {'en': '<i>Common causes: little SOL for rent, slippage, route fell apart.', 'zh': '<i>常见原因：租金 SOL 不足、滑点、路由失效。', 'es': '<i>Causas comunes: poco SOL para renta, deslizamiento, ruta rota.</i>', 'tr': '<i>Sık nedenler: kira için az SOL, kayma, rota bozuldu.</i>'}), ('<i>выбери позицию</i>', {'en': '<i>pick a position</i>', 'zh': '<i>选择持仓</i>', 'es': '<i>elige una posición</i>', 'tr': '<i>pozisyon seç</i>'}), ('<i>допустимое отклонение цены при исполнении сделки</i>', {'en': '<i>allowed price deviation on execution</i>', 'zh': '<i>成交允许的价格偏差</i>', 'es': '<i>desviación de precio permitida al ejecutar</i>', 'tr': '<i>uygulamada izin verilen fiyat sapması</i>'}), ('<i>не задан</i>', {'en': '<i>not set</i>', 'zh': '<i>未设置</i>', 'es': '<i>sin definir</i>', 'tr': '<i>ayarlı değil</i>'}), ('<i>отмеченный — текущий, им идут сделки</i>', {'en': '<i>the marked one is current, trades go through it</i>', 'zh': '<i>标记的是当前钱包，交易走它</i>', 'es': '<i>la marcada es la actual, las operaciones van por ella</i>', 'tr': '<i>işaretli olan güncel, işlemler ondan geçer</i>'}), ('<i>отсортировано по ликвидности</i>', {'en': '<i>sorted by liquidity</i>', 'zh': '<i>按流动性排序</i>', 'es': '<i>ordenado por liquidez</i>', 'tr': '<i>likiditeye göre sıralı</i>'}), ('<i>пока пусто — здесь появятся сделки и выводы</i>', {'en': '<i>empty for now — trades and withdrawals will appear here</i>', 'zh': '<i>暂时为空——交易和提现将出现在这里</i>', 'es': '<i>vacío por ahora — aquí aparecerán operaciones y retiros</i>', 'tr': '<i>şimdilik boş — işlemler ve çekimler burada görünecek</i>'}), ('<i>пока пусто — открой карту токена и нажми «В избранное»</i>', {'en': '<i>empty for now — open a token card and tap “Add to favorites”</i>', 'zh': '<i>暂时为空——打开代币卡片并点“加入收藏”</i>', 'es': '<i>vacío por ahora — abre una tarjeta y pulsa “A favoritos”</i>', 'tr': '<i>şimdilik boş — kart aç ve “Favorilere ekle”ye bas</i>'}), ('<i>пока пусто — открой карту токена и нажми «Сигнал»</i>', {'en': '<i>empty for now — open a token card and tap “Alert”</i>', 'zh': '<i>暂时为空——打开代币卡片并点“信号”</i>', 'es': '<i>vacío por ahora — abre una tarjeta y pulsa “Alerta”</i>', 'tr': '<i>şimdilik boş — kart aç ve “Alarm”a bas</i>'}), ('<i>пусто — открой карту токена и нажми «Лимит»</i>', {'en': '<i>empty — open a token card and tap “Limit”</i>', 'zh': '<i>为空——打开代币卡片并点“限价”</i>', 'es': '<i>vacío — abre una tarjeta y pulsa “Límite”</i>', 'tr': '<i>boş — kart aç ve “Limit”e bas</i>'}), ('<i>риск-параметры, язык и история — кнопками ниже</i>', {'en': '<i>risk settings, language and history are the buttons below</i>', 'zh': '<i>风险参数、语言和历史在下方按钮</i>', 'es': '<i>riesgo, idioma e historial están en los botones de abajo</i>', 'tr': '<i>risk, dil ve geçmiş aşağıdaki butonlarda</i>'}), ('<i>стоп подтягивается за ценой и срабатывает при откате на заданный процент</i>', {'en': '<i>the stop follows the price up and fires on a pullback of the set percent</i>', 'zh': '<i>止损跟随价格上涨，回撤设定百分比时触发</i>', 'es': '<i>el stop sigue al precio y salta al retroceder el porcentaje fijado</i>', 'tr': '<i>stop fiyatı izler, belirlenen yüzdede geri çekilmede tetikler</i>'}), ('<i>частичный выход оставляет остаток под стоп и тейк</i>', {'en': '<i>a partial exit leaves the rest under stop and take</i>', 'zh': '<i>部分出场会把剩余留给止损和止盈</i>', 'es': '<i>una salida parcial deja el resto bajo stop y take</i>', 'tr': '<i>kısmi çıkış kalanı stop ve kâr altında bırakır</i>'}), ('[А-Яа-яЁёA-Za-z]', {'en': '[A-Za-zА-Яа-яЁё]', 'zh': '[A-Za-zА-Яа-яЁё]', 'es': '[A-Za-zА-Яа-яЁё]', 'tr': '[A-Za-zА-Яа-яЁё]'}), ('В избранном', {'en': 'In favorites', 'zh': '已收藏', 'es': 'En favoritos', 'tr': 'Favorilerde'}), ('Введи процент от 0.1 до 50. <i>например 7.5</i>', {'en': 'Enter a percent from 0.1 to 50. <i>e.g. 7.5</i>', 'zh': '输入 0.1 到 50 的百分比。<i>例如 7.5</i>', 'es': 'Introduce un porcentaje de 0.1 a 50. <i>p. ej. 7.5</i>', 'tr': '0.1 ile 50 arası yüzde gir. <i>ör. 7.5</i>'}), ('Встроенный набор уже стоит. Хочешь заменить — пришли', {'en': 'The built-in set is already on. To replace it, send', 'zh': '内置表情已启用。要替换就发送', 'es': 'El set integrado ya está puesto. Para cambiarlo, envía', 'tr': 'Yerleşik set zaten açık. Değiştirmek için gönder'}), ('Выбери сторону: купить на просадке или продать на росте.', {'en': 'Pick a side: buy the dip or sell the pump.', 'zh': '选择方向：抄底买入或拉高卖出。', 'es': 'Elige lado: comprar la caída o vender el pump.', 'tr': 'Taraf seç: düşüşte al ya da yükselişte sat.'}), ('Выбрать для сделок', {'en': 'Use for trades', 'zh': '用于交易', 'es': 'Usar para operar', 'tr': 'İşlemler için seç'}), ('Вывод в один тап на любой адрес. Держи 0.005–0.01 SOL на комиссии и ренту.', {'en': 'Withdraw in one tap to any address. Keep 0.005–0.01 SOL for fees and rent.', 'zh': '一键提现到任意地址。留 0.005–0.01 SOL 付手续费和租金。', 'es': 'Retira en un toque a cualquier dirección. Deja 0.005–0.01 SOL para comisiones y renta.', 'tr': 'Tek dokunuşla her adrese çek. Ücret ve kira için 0.005–0.01 SOL tut.'}), ('Выкл', {'en': 'Off', 'zh': '关闭', 'es': 'Off', 'tr': 'Kapalı'}), ('Есть риск рага: права, ликвидность или концентрация.', {'en': 'Rug risk: authorities, liquidity or concentration.', 'zh': '有跑路风险：权限、流动性或集中度。', 'es': 'Riesgo de rug: permisos, liquidez o concentración.', 'tr': 'Rug riski: yetkiler, likidite veya yoğunlaşma.'}), ('ИИ-советник', {'en': 'AI advisor', 'zh': 'AI 顾问', 'es': 'Asesor IA', 'tr': 'AI danışman'}), ('Избранное', {'en': 'Favorites', 'zh': '收藏', 'es': 'Favoritos', 'tr': 'Favoriler'}), ('Использование: <code>/broadcast текст</code>', {'en': 'Usage: <code>/broadcast text</code>', 'zh': '用法：<code>/broadcast 文本</code>', 'es': 'Uso: <code>/broadcast texto</code>', 'tr': 'Kullanım: <code>/broadcast metin</code>'}), ('К списку', {'en': 'To list', 'zh': '回列表', 'es': 'A la lista', 'tr': 'Listeye'}), ('К токену', {'en': 'To token', 'zh': '回代币', 'es': 'Al token', 'tr': 'Tokene'}), ('Капитализация выше', {'en': 'Market cap above', 'zh': '市值高于', 'es': 'Capitalización mayor', 'tr': 'Piyasa değeri üstü'}), ('Карты токенов, графики, поиск и снайпы работают и без кошелька —', {'en': 'Token cards, charts, search and snipes work without a wallet —', 'zh': '代币卡片、图表、搜索和狙击无需钱包即可使用——', 'es': 'Tarjetas, gráficos, búsqueda y snipes funcionan sin cartera —', 'tr': 'Kartlar, grafikler, arama ve snipelar cüzdansız çalışır —'}), ('Купить всё равно', {'en': 'Buy anyway', 'zh': '仍然买入', 'es': 'Comprar igual', 'tr': 'Yine de al'}), ('Купить ниже', {'en': 'Buy lower', 'zh': '低位买入', 'es': 'Comprar más abajo', 'tr': 'Daha alttan al'}), ('Ликвидность ниже', {'en': 'Liquidity below', 'zh': '流动性低于', 'es': 'Liquidez menor', 'tr': 'Likidite altı'}), ('Мои кошельки', {'en': 'My wallets', 'zh': '我的钱包', 'es': 'Mis carteras', 'tr': 'Cüzdanlarım'}), ('Мои ордера', {'en': 'My orders', 'zh': '我的挂单', 'es': 'Mis órdenes', 'tr': 'Emirlerim'}), ('Мои сигналы', {'en': 'My alerts', 'zh': '我的信号', 'es': 'Mis alertas', 'tr': 'Alarmlarım'}), ('Монеты остаются на твоём адресе — бот только собирает и подписывает сделки, вывести без тебя не может.</i>', {'en': "Coins stay at your address — the bot only builds and signs trades, it can't withdraw without you.</i>", 'zh': '币留在你的地址——机器人只构建和签名交易，无法擅自提现。</i>', 'es': 'Las monedas siguen en tu dirección — el bot solo arma y firma, no puede retirar sin ti.</i>', 'tr': 'Coinler adresinde kalır — bot sadece kurar ve imzalar, sensiz çekemez.</i>'}), ('Моя статистика', {'en': 'My stats', 'zh': '我的统计', 'es': 'Mis stats', 'tr': 'İstatistiğim'}), ('Начисление идёт с продаж, покупки бесплатны.</i>', {'en': 'The fee comes from sells, buys are free.</i>', 'zh': '费用来自卖出，买入免费。</i>', 'es': 'La comisión sale de las ventas, las compras son gratis.</i>', 'tr': 'Ücret satışlardan alınır, alımlar ücretsiz.</i>'}), ('Нужен адрес Solana, 32–44 символа.', {'en': 'A Solana address is needed, 32–44 chars.', 'zh': '需要 Solana 地址，32–44 个字符。', 'es': 'Hace falta una dirección Solana, 32–44 caracteres.', 'tr': 'Solana adresi gerek, 32–44 karakter.'}), ('Перед покупкой показываю цену, капитализацию, ликвидность, объёмы, динамику,', {'en': 'Before buying I show price, market cap, liquidity, volume, momentum,', 'zh': '买入前展示价格、市值、流动性、成交量、走势，', 'es': 'Antes de comprar muestro precio, capitalización, liquidez, volumen, momentum,', 'tr': 'Alımdan önce fiyat, piyasa değeri, likidite, hacim, momentum gösteririm,'}), ('Повтори с другой суммой.</i>', {'en': 'Retry with another amount.</i>', 'zh': '换个金额重试。</i>', 'es': 'Reintenta con otro importe.</i>', 'tr': 'Başka tutarla tekrar dene.</i>'}), ('Пока работаю только в сети Solana. Пришли адрес токена Solana', {'en': 'Solana only for now. Send a Solana token address', 'zh': '目前仅支持 Solana。请发 Solana 代币地址', 'es': 'Solo Solana por ahora. Envía una dirección de Solana', 'tr': 'Şimdilik sadece Solana. Solana adresi gönder'}), ('Привяжи кошелёк — 20 запросов в день, счётчик обнуляется каждые сутки.</i>', {'en': 'Connect a wallet — 20 requests a day, the counter resets daily.</i>', 'zh': '连接钱包——每天 20 次，每日重置。</i>', 'es': 'Conecta una cartera — 20 peticiones al día, el contador se reinicia a diario.</i>', 'tr': 'Cüzdan bağla — günde 20 istek, sayaç her gün sıfırlanır.</i>'}), ('Привяжи кошелёк — будет 20 запросов в день.', {'en': 'Connect a wallet — you get 20 requests a day.', 'zh': '连接钱包——每天 20 次。', 'es': 'Conecta una cartera — tendrás 20 peticiones al día.', 'tr': 'Cüzdan bağla — günde 20 istek alırsın.'}), ('Присылаешь сид-фразу — из неё выводится адрес, фраза шифруется и стирается', {'en': 'Send the seed phrase — the address is derived from it, the phrase is encrypted and wiped', 'zh': '发送助记词——由它派生地址，助记词加密后擦除', 'es': 'Envía la frase semilla — de ella sale la dirección, se cifra y se borra', 'tr': 'Seed cümleyi gönder — adres ondan türetilir, cümle şifrelenip silinir'}), ('Пришли адрес токена — соберу карту.', {'en': "Send the token address — I'll build the card.", 'zh': '发送代币地址——我来建卡片。', 'es': 'Envía la dirección del token — haré la tarjeta.', 'tr': 'Token adresini gönder — kartı hazırlayayım.'}), ('Пришли адрес токена — соберу карту: цена, объёмы, ликвидность,', {'en': "Send the token address — I'll build the card: price, volume, liquidity,", 'zh': '发送代币地址——我来建卡片：价格、成交量、流动性，', 'es': 'Envía la dirección — haré la tarjeta: precio, volumen, liquidez,', 'tr': 'Token adresini gönder — kart: fiyat, hacim, likidite,'}), ('Пришли процент от 1 до 100 — сколько от свободного баланса повторять.', {'en': 'Send a percent from 1 to 100 — how much of free balance to mirror.', 'zh': '发送 1 到 100 的百分比——按空闲余额的多少复制。', 'es': 'Envía un porcentaje de 1 a 100 — cuánto del saldo libre copiar.', 'tr': '1 ile 100 arası yüzde gönder — boş bakiyenin ne kadarını kopyalayacağını.'}), ('Пришли тикер, название или адрес токена — найду и покажу карту с графиком.', {'en': "Send a ticker, name or token address — I'll find it and show a card with chart.", 'zh': '发送代号、名称或代币地址——我找到并展示带图表的卡片。', 'es': 'Envía ticker, nombre o dirección — lo encuentro y muestro la tarjeta con gráfico.', 'tr': 'Sembol, ad ya da adres gönder — bulur, grafikli kart gösteririm.'}), ('Продать выше', {'en': 'Sell higher', 'zh': '高位卖出', 'es': 'Vender más arriba', 'tr': 'Daha yüksekten sat'}), ('Разбираю вход, риск и выход по свежим данным токена: цена, ликвидность,', {'en': 'I read entry, risk and exit from fresh token data: price, liquidity,', 'zh': '我用最新代币数据判断入场、风险和出场：价格、流动性，', 'es': 'Analizo entrada, riesgo y salida con datos frescos: precio, liquidez,', 'tr': 'Giriş, risk ve çıkışı taze verilerle okurum: fiyat, likidite,'}), ('С каждого процента комиссии приглашённого тебе идёт часть. Начисленное копится,', {'en': "You get a cut of every percent of an invitee's fee. Accrued sums build up,", 'zh': '受邀者每 1% 手续费中你都有分成。累计金额会累积，', 'es': 'Recibes parte de cada porcentaje de comisión del invitado. Lo acumulado crece,', 'tr': 'Davetlinin her yüzde komisyonundan pay alırsın. Biriken artar,'}), ('Свой вариант', {'en': 'Custom', 'zh': '自定义', 'es': 'Personalizado', 'tr': 'Özel'}), ('Сейчас в топе на Solana:', {'en': 'Trending on Solana right now:', 'zh': 'Solana 当前热门：', 'es': 'En tendencia en Solana ahora:', 'tr': "Solana'da şu an trend:"}), ('Сумма — сколько тратить на вход.</i>', {'en': 'Amount — how much to spend on entry.</i>', 'zh': '金额——入场花多少。</i>', 'es': 'Importe — cuánto gastar en la entrada.</i>', 'tr': 'Tutar — girişe ne kadar harcanacak.</i>'}), ('Цена выше', {'en': 'Price above', 'zh': '价格高于', 'es': 'Precio mayor', 'tr': 'Fiyat üstü'}), ('Цена ниже', {'en': 'Price below', 'zh': '价格低于', 'es': 'Precio menor', 'tr': 'Fiyat altı'}), ('Экспорт CSV', {'en': 'Export CSV', 'zh': '导出 CSV', 'es': 'Exportar CSV', 'tr': 'CSV dışa aktar'}), ('Этот адрес из другого блокчейна. Работаю в сети Solana —', {'en': 'This address is from another chain. I work on Solana —', 'zh': '这个地址来自其他链。我只在 Solana 上工作——', 'es': 'Esta dirección es de otra red. Trabajo en Solana —', 'tr': "Bu adres başka ağdan. Solana'da çalışıyorum —"}), ('адрес токена не найден', {'en': 'token address not found', 'zh': '未找到代币地址', 'es': 'dirección del token no encontrada', 'tr': 'token adresi bulunamadı'}), ('баланса', {'en': 'balance', 'zh': '余额', 'es': 'saldo', 'tr': 'bakiye'}), ('берёт профит на росте, но не даёт отдать всё назад', {'en': 'takes profit on the way up but never gives it all back', 'zh': '上涨时锁定利润，不会全部回吐', 'es': 'toma ganancia en subida pero no lo devuelve todo', 'tr': 'yükselişte kâr alır ama hepsini geri vermez'}), ('в избранном', {'en': 'in favorites', 'zh': '已收藏', 'es': 'en favoritos', 'tr': 'favorilerde'}), ('возраст, держателей и проверку прав. График — по кнопке.', {'en': 'age, holders and authority checks. Chart is a button.', 'zh': '年龄、持有人和权限检查。图表在按钮里。', 'es': 'edad, holders y permisos. El gráfico es un botón.', 'tr': 'yaş, holder ve yetki kontrolleri. Grafik butonda.'}), ('выше', {'en': 'above', 'zh': '高于', 'es': 'arriba', 'tr': 'üstü'}), ('выше которой продавать.', {'en': 'above which to sell.', 'zh': '高于此价卖出。', 'es': 'por encima de la cual vender.', 'tr': 'üstünde satılacak.'}), ('держатели, проверка прав.', {'en': 'holders, authority checks.', 'zh': '持有人、权限检查。', 'es': 'holders, permisos.', 'tr': 'holder, yetki kontrolü.'}), ('закрываю…', {'en': 'closing…', 'zh': '平仓中…', 'es': 'cerrando…', 'tr': 'kapatıyorum…'}), ('заявка на выплату — кнопкой в разделе.', {'en': 'payout request is a button in the section.', 'zh': '提现申请在该板块的按钮里。', 'es': 'la solicitud de pago es un botón en la sección.', 'tr': 'ödeme talebi bölümdeki butonda.'}), ('заявка отправлена', {'en': 'request sent', 'zh': '申请已发送', 'es': 'solicitud enviada', 'tr': 'talep gönderildi'}), ('заявка отправлена модераторам', {'en': 'request sent to moderators', 'zh': '申请已发送给版主', 'es': 'solicitud enviada a moderadores', 'tr': 'talep moderatörlere gönderildi'}), ('и проверку прав. Заходить стоит в первые минуты, дальше цена улетает.</i>', {'en': 'and authority checks. Worth entering in the first minutes, later the price flies.</i>', 'zh': '和权限检查。值得在最初几分钟进场，之后价格就飞了。</i>', 'es': 'y permisos. Merece entrar en los primeros minutos, luego el precio vuela.</i>', 'tr': 've yetki kontrolü. İlk dakikalarda girmeye değer, sonra fiyat uçar.</i>'}), ('из чата. Средства остаются на твоём адресе, бот лишь подписывает сделки.', {'en': 'from chat. Funds stay at your address, the bot only signs trades.', 'zh': '从聊天里。资金留在你的地址，机器人只签名。', 'es': 'del chat. Los fondos siguen en tu dirección, el bot solo firma.', 'tr': 'sohbetten. Fonlar adresinde kalır, bot sadece imzalar.'}), ('капитализацию в $, выше которой сигналить', {'en': 'market cap in $, above which to alert', 'zh': '市值（$），高于此值发信号', 'es': 'capitalización en $, por encima de la cual avisar', 'tr': 'piyasa değeri ($), üstünde alarm'}), ('капитализация выше', {'en': 'market cap above', 'zh': '市值高于', 'es': 'capitalización mayor', 'tr': 'piyasa değeri üstü'}), ('капитализация, динамика 1ч/6ч/24ч.', {'en': 'market cap, 1h/6h/24h moves.', 'zh': '市值、1/6/24 小时变化。', 'es': 'capitalización, cambios 1h/6h/24h.', 'tr': 'piyasa değeri, 1s/6s/24s hareketler.'}), ('клиент не найден', {'en': 'client not found', 'zh': '未找到用户', 'es': 'cliente no encontrado', 'tr': 'müşteri bulunamadı'}), ('копитрейдинга', {'en': 'copytrading', 'zh': '跟单', 'es': 'copytrading', 'tr': 'kopya'}), ('кошелёк выберешь при покупке', {'en': "you'll pick the wallet at purchase", 'zh': '购买时选择钱包', 'es': 'elegirás la cartera al comprar', 'tr': 'cüzdanı alımda seçersin'}), ('кошелёк не найден', {'en': 'wallet not found', 'zh': '未找到钱包', 'es': 'cartera no encontrada', 'tr': 'cüzdan bulunamadı'}), ('кошелёк отвязан', {'en': 'wallet unlinked', 'zh': '钱包已解绑', 'es': 'cartera desvinculada', 'tr': 'cüzdan ayrıldı'}), ('ликвидность в $, ниже которой сигналить', {'en': 'liquidity in $, below which to alert', 'zh': '流动性（$），低于此值发信号', 'es': 'liquidez en $, por debajo de la cual avisar', 'tr': 'likidite ($), altında alarm'}), ('ликвидность ниже', {'en': 'liquidity below', 'zh': '流动性低于', 'es': 'liquidez menor', 'tr': 'likidite altı'}), ('мало — лучше цена, но сделка может не пройти', {'en': 'low — better price, but the trade may fail', 'zh': '低——价格更好，但可能成交不了', 'es': 'bajo — mejor precio, pero puede no ejecutarse', 'tr': 'az — daha iyi fiyat, ama işlem geçmeyebilir'}), ('много — пройдёт всегда, но вход будет хуже', {'en': 'high — always fills, but the entry is worse', 'zh': '高——总能成交，但入场更差', 'es': 'alto — siempre ejecuta, pero peor entrada', 'tr': 'çok — her zaman geçer, ama giriş kötü'}), ('модераторы не заданы', {'en': 'moderators not set', 'zh': '未设置版主', 'es': 'moderadores sin definir', 'tr': 'moderatör ayarlı değil'}), ('назад, галочка, крестик, лого, ракета, молния, щит, замок, монета, дом, звезда.', {'en': 'back, check, cross, logo, rocket, bolt, shield, lock, coin, home, star.', 'zh': '返回、勾、叉、标志、火箭、闪电、盾、锁、币、主页、星。', 'es': 'atrás, check, cruz, logo, cohete, rayo, escudo, candado, moneda, casa, estrella.', 'tr': 'geri, tik, çarpı, logo, roket, şimşek, kalkan, kilit, coin, ev, yıldız.'}), ('например <code>0.03</code>', {'en': 'e.g. <code>0.03</code>', 'zh': '例如 <code>0.03</code>', 'es': 'p. ej. <code>0.03</code>', 'tr': 'ör. <code>0.03</code>'}), ('например <code>0.4</code>', {'en': 'e.g. <code>0.4</code>', 'zh': '例如 <code>0.4</code>', 'es': 'p. ej. <code>0.4</code>', 'tr': 'ör. <code>0.4</code>'}), ('например <code>12</code>', {'en': 'e.g. <code>12</code>', 'zh': '例如 <code>12</code>', 'es': 'p. ej. <code>12</code>', 'tr': 'ör. <code>12</code>'}), ('например <code>75</code>', {'en': 'e.g. <code>75</code>', 'zh': '例如 <code>75</code>', 'es': 'p. ej. <code>75</code>', 'tr': 'ör. <code>75</code>'}), ('например <code>8</code>', {'en': 'e.g. <code>8</code>', 'zh': '例如 <code>8</code>', 'es': 'p. ej. <code>8</code>', 'tr': 'ör. <code>8</code>'}), ('не расшифровался', {'en': 'could not be decrypted', 'zh': '无法解密', 'es': 'no se descifró', 'tr': 'çözülemedi'}), ('неизвестно', {'en': 'unknown', 'zh': '未知', 'es': 'desconocido', 'tr': 'bilinmiyor'}), ('ниже', {'en': 'below', 'zh': '低于', 'es': 'abajo', 'tr': 'altı'}), ('ниже которой покупать.', {'en': 'below which to buy.', 'zh': '低于此价买入。', 'es': 'por debajo de la cual comprar.', 'tr': 'altında alınacak.'}), ('обновляю…', {'en': 'refreshing…', 'zh': '刷新中…', 'es': 'actualizando…', 'tr': 'yeniliyorum…'}), ('ордер потерялся, начни заново', {'en': 'order lost, start over', 'zh': '挂单丢失，请重新开始', 'es': 'orden perdida, empieza de nuevo', 'tr': 'emir kayboldu, baştan başla'}), ('перевода', {'en': 'transfer', 'zh': '转账', 'es': 'transferencia', 'tr': 'transfer'}), ('по твоим фильтрам, Лимитки держат риск.</i>', {'en': 'by your filters, Limits hold the risk.</i>', 'zh': '按你的筛选，限价控制风险。</i>', 'es': 'por tus filtros, Límites controla el riesgo.</i>', 'tr': 'filtrelerine göre, Limitler riski tutar.</i>'}), ('поднять можно в настройках.', {'en': 'you can raise it in settings.', 'zh': '可在设置中提高。', 'es': 'puedes subirlo en ajustes.', 'tr': 'ayarlarda yükseltebilirsin.'}), ('покупаю…', {'en': 'buying…', 'zh': '买入中…', 'es': 'comprando…', 'tr': 'alıyorum…'}), ('пришли адрес токена Solana или ссылку pump.fun.', {'en': 'send a Solana token address or a pump.fun link.', 'zh': '请发 Solana 代币地址或 pump.fun 链接。', 'es': 'envía una dirección de Solana o un enlace de pump.fun.', 'tr': 'Solana adresi ya da pump.fun linki gönder.'}), ('пусто', {'en': 'empty', 'zh': '为空', 'es': 'vacío', 'tr': 'boş'}), ('сайт', {'en': 'site', 'zh': '网站', 'es': 'sitio', 'tr': 'site'}), ('сделок пока нет', {'en': 'no trades yet', 'zh': '暂无交易', 'es': 'aún no hay operaciones', 'tr': 'henüz işlem yok'}), ('сигнал потерялся, начни заново', {'en': 'alert lost, start over', 'zh': '信号丢失，请重新开始', 'es': 'alerta perdida, empieza de nuevo', 'tr': 'alarm kayboldu, baştan başla'}), ('список:', {'en': 'list:', 'zh': '列表：', 'es': 'lista:', 'tr': 'liste:'}), ('срабатывают без тебя, каждые 10 секунд.', {'en': 'fire without you, every 10 seconds.', 'zh': '每 10 秒自动触发，无需你操作。', 'es': 'saltan sin ti, cada 10 segundos.', 'tr': 'sensiz, her 10 saniyede tetikler.'}), ('торгует мемкоины, а не держит один токен.</i>', {'en': 'trades memecoins rather than holding one token.</i>', 'zh': '在交易 meme 币，而不是死拿一个代币。</i>', 'es': 'opera memecoins en vez de tener un token.</i>', 'tr': 'tek token tutmak yerine memecoin işlem yapar.</i>'}), ('трейлинг: <b>выкл</b> <i>стоп стоит на месте</i>', {'en': 'trailing: <b>off</b> <i>the stop stays put</i>', 'zh': '追踪：<b>关闭</b> <i>止损固定</i>', 'es': 'trailing: <b>off</b> <i>el stop se queda fijo</i>', 'tr': 'takip: <b>kapalı</b> <i>stop yerinde</i>'}), ('убрал из избранного', {'en': 'removed from favorites', 'zh': '已取消收藏', 'es': 'quitado de favoritos', 'tr': 'favorilerden çıkarıldı'}), ('цена выше', {'en': 'price above', 'zh': '价格高于', 'es': 'precio mayor', 'tr': 'fiyat üstü'}), ('цена ниже', {'en': 'price below', 'zh': '价格低于', 'es': 'precio menor', 'tr': 'fiyat altı'}), ('цену в $, выше которой сигналить', {'en': 'price in $, above which to alert', 'zh': '价格（$），高于此值发信号', 'es': 'precio en $, por encima del cual avisar', 'tr': 'fiyat ($), üstünde alarm'}), ('цену в $, ниже которой сигналить', {'en': 'price in $, below which to alert', 'zh': '价格（$），低于此值发信号', 'es': 'precio en $, por debajo del cual avisar', 'tr': 'fiyat ($), altında alarm'}), ('ℹ️ Этот кошелёк уже привязан', {'en': 'ℹ️ This wallet is already linked', 'zh': 'ℹ️ 该钱包已连接', 'es': 'ℹ️ Esta cartera ya está vinculada', 'tr': 'ℹ️ Bu cüzdan zaten bağlı'}), ('✅ набор обновлён', {'en': '✅ set updated', 'zh': '✅ 表情已更新', 'es': '✅ set actualizado', 'tr': '✅ set güncellendi'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<i>кнопки считаются от свободного баланса</i>', {'en': '<i>buttons count from free balance</i>', 'zh': '<i>按钮按空闲余额计算</i>', 'es': '<i>los botones se calculan del saldo libre</i>', 'tr': '<i>butonlar boş bakiyeden hesaplanır</i>'}), ('[А-Яа-яЁёA-Za-z]', {'en': '[A-Za-z]', 'zh': '[A-Za-z]', 'es': '[A-Za-z]', 'tr': '[A-Za-z]'}), ('Выключить', {'en': 'Disable', 'zh': '关闭', 'es': 'Desactivar', 'tr': 'Kapat'}), ('Выключено', {'en': 'Disabled', 'zh': '已关闭', 'es': 'Desactivado', 'tr': 'Kapalı'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)

_PREV2 = localize

def localize(text, lang=None):
    lg = lang
    if not lg:
        try:
            lg = CUR.get("v")
        except Exception:
            lg = None
    try:
        return _PREV2(text, lang) if lang else _PREV2(text)
    except TypeError:
        return _PREV2(text)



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
    if lang == "ru" and not re.search("[A-Za-z]", text):
        return text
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
        if lang != "ru" and not re.search("[А-Яа-яЁё]", text):
            return text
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
        if lang != "ru" and not re.search("[А-Яа-яЁё]", text):
            return text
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


# == GWORDS ==
_WORDS["en"].update({"карт":"card","работ":"work","без":"without","привяз":"link","привяж":"link","останов":"stopped","захочешь":"want","подписыва":"signs","шифру":"encrypted","удаля":"deleted","смотри":"browse","распознан":"recognized","подойд":"works","начни":"start","заново":"over","обновить":"refresh"})
_WORDS["zh"].update({"карт":"卡片","работ":"工作","без":"无需","привяз":"绑定","привяж":"绑定","останов":"停下","захочешь":"想要","подписыва":"签名","шифру":"加密","удаля":"删除","смотри":"浏览","распознан":"无法识别","подойд":"可以","начни":"开始","заново":"重新","обновить":"刷新"})
_WORDS["es"].update({"карт":"tarjeta","работ":"funcionan","без":"sin","привяз":"vincular","привяж":"vincula","останов":"detenido","захочешь":"quieres","подписыва":"firma","шифру":"cifra","удаля":"elimina","смотри":"mira","распознан":"no reconocida","подойд":"sirve","начни":"empieza","заново":"de nuevo","обновить":"actualizar"})
_WORDS["tr"].update({"карт":"kart","работ":"çalışır","без":"olmadan","привяз":"bağla","привяж":"bağla","останов":"durdu","захочешь":"istersen","подписыва":"imzalar","шифру":"şifrelenir","удаля":"silinir","смотри":"göz at","распознан":"tanınmadı","подойд":"olur","начни":"başla","заново":"baştan","обновить":"yenile"})
# == GPHRASES ==
_EXTRA.update({
    "<b>TON</b> — работает, торговля открыта": {},
    "<i>Solana уже в разработке: подключим, как только будет готова. Пока весь терминал живёт в TON.</i>": {},

"кошелёк не привязан": {"en":"wallet not linked","zh":"钱包未绑定","es":"cartera no vinculada","tr":"cüzdan bağlı değil"},
"карты токенов, графики, поиск и снайпы работают и без кошелька — он нужен только для": {"en":"token cards, charts, search and snipes work without a wallet — you need one only for","zh":"代币卡、图表、搜索和狙击无需钱包——钱包仅用于","es":"las tarjetas, gráficos, búsqueda y snipes funcionan sin cartera — solo la necesitas para","tr":"token kartları, grafikler, arama ve snipe'lar cüzdansız çalışır — cüzdan yalnızca şunun için gerekir:"},
"как подключить:": {"en":"how to link:","zh":"如何绑定：","es":"cómo vincular:","tr":"nasıl bağlanır:"},
"нажми «привязать кошелёк»": {"en":"tap Link wallet","zh":"点按「绑定钱包」","es":"pulsa Vincular cartera","tr":"Cüzdan bağla ya bas"},
"пришли сид-фразу одним сообщением, 12 или 24 слова": {"en":"send the seed phrase in one message, 12 or 24 words","zh":"用一条消息发送助记词，12 或 24 个词","es":"envía la frase semilla en un mensaje, 12 o 24 palabras","tr":"seed ifadeyi tek mesajda gönder, 12 veya 24 kelime"},
"бот вернёт тебя ровно туда, где остановился": {"en":"the bot returns you exactly where you stopped","zh":"机器人会把你送回原处","es":"el bot te devuelve justo donde lo dejaste","tr":"bot seni tam kaldığın yere döndürür"},
"фраза шифруется на сервере, сообщение с ней удаляется.": {"en":"the phrase is encrypted on the server and the message is deleted.","zh":"助记词在服务器上加密，消息会被删除。","es":"la frase se cifra en el servidor y el mensaje se elimina.","tr":"ifade sunucuda şifrelenir, mesaj silinir."},
"средства остаются на твоём адресе — бот только подписывает сделки.": {"en":"funds stay on your address — the bot only signs trades.","zh":"资金留在你的地址——机器人只签名交易。","es":"los fondos se quedan en tu dirección — el bot solo firma operaciones.","tr":"fonlar adresinde kalır — bot yalnızca işlemleri imzalar."},
"поиск токена": {"en":"token search","zh":"代币搜索","es":"búsqueda de token","tr":"token arama"},
"пришли адрес токена — покажу карту, график, объёмы, ликвидность и держателей.": {"en":"send the token address — I will show the card, chart, volume, liquidity and holders.","zh":"发送代币地址——我会显示卡片、图表、成交量、流动性和持有者。","es":"envía la dirección del token — mostraré la tarjeta, gráfico, volumen, liquidez y tenedores.","tr":"token adresini gönder — kart, grafik, hacim, likidite ve sahipleri gösteririm."},
"кошелёк не нужен. подойдёт и ссылка pump.fun.": {"en":"no wallet needed. A pump.fun link works too.","zh":"无需钱包。pump.fun 链接也可以。","es":"no se necesita cartera. Un enlace de pump.fun también sirve.","tr":"cüzdan gerekmez. pump.fun bağlantısı da olur."},
"смотри без кошелька:": {"en":"browse without a wallet:","zh":"无需钱包浏览：","es":"mira sin cartera:","tr":"cüzdansız göz at:"},
"кошелёк нужен только для сделок — привяжи сид-фразой, когда захочешь купить": {"en":"you need a wallet only for trades — link it with a seed phrase when you want to buy","zh":"钱包仅在交易时需要——想买时用助记词绑定","es":"solo necesitas cartera para operar — vincúlala con la frase semilla cuando quieras comprar","tr":"cüzdan yalnızca işlemler için gerekir — almak istediğinde seed ifadeyle bağla"},
"фраза шифруется на сервере, средства остаются на твоём адресе.": {"en":"the phrase is encrypted on the server, funds stay on your address.","zh":"助记词在服务器上加密，资金留在你的地址。","es":"la frase se cifra en el servidor, los fondos se quedan en tu dirección.","tr":"ifade sunucuda şifrelenir, fonlar adresinde kalır."},
"привязать кошелёк": {"en":"link wallet","zh":"绑定钱包","es":"vincular cartera","tr":"cüzdan bağla"},
"адрес не распознан": {"en":"address not recognized","zh":"地址无法识别","es":"dirección no reconocida","tr":"adres tanınmadı"},
"нужен адрес токена (32–44 символа) или ссылка pump.fun.": {"en":"need a token address (32–44 chars) or a pump.fun link.","zh":"需要代币地址（32–44 个字符）或 pump.fun 链接。","es":"se necesita una dirección de token (32–44 caracteres) o un enlace de pump.fun.","tr":"token adresi (32–44 karakter) veya pump.fun bağlantısı gerekir."},
})
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)
# == GPHRASES2 ==
_WORDS["en"].update({"нужен":"needed","для":"for","сделок":"trades","когда":"when","привяжи":"link","сид":"seed","фразой":"phrase"})
_WORDS["zh"].update({"нужен":"需要","для":"用于","сделок":"交易","когда":"当","привяжи":"绑定","сид":"助记词","фразой":"短语"})
_WORDS["es"].update({"нужен":"necesario","для":"para","сделок":"operaciones","когда":"cuando","привяжи":"vincula","сид":"semilla","фразой":"frase"})
_WORDS["tr"].update({"нужен":"gerekir","для":"için","сделок":"işlem","когда":"zaman","привяжи":"bağla","сид":"seed","фразой":"ifade"})
_EXTRA.update({
"<b>смотри без кошелька:</b> поиск токенов, карты, графики, снайпы, копитрейдинг": {"en":"<b>Browse without a wallet:</b> token search, cards, charts, snipes, copytrading","zh":"<b>无需钱包浏览：</b>代币搜索、卡片、图表、狙击、跟单","es":"<b>Mira sin cartera:</b> búsqueda de tokens, tarjetas, gráficos, snipes, copytrading","tr":"<b>Cüzdansız göz at:</b> token arama, kartlar, grafikler, snipe'lar, copytrading"},
"<b>кошелёк нужен только для сделок</b> — привяжи сид-фразой, когда захочешь купить": {"en":"<b>You need a wallet only for trades</b> — link it with a seed phrase when you want to buy","zh":"<b>钱包仅在交易时需要</b>——想买时用助记词绑定","es":"<b>Solo necesitas cartera para operar</b> — vincúlala con la frase semilla cuando quieras comprar","tr":"<b>Cüzdan yalnızca işlemler için gerekir</b> — almak istediğinde seed ifadeyle bağla"},
})
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


for _k, _v in [('лимиты риска', {'en': 'Risk limits', 'zh': '风险限额', 'es': 'Límites de riesgo', 'tr': 'Risk limitleri'}), ('язык', {'en': 'Language', 'zh': '语言', 'es': 'Idioma', 'tr': 'Dil'}), ('стоп-лосс', {'en': 'Stop loss', 'zh': '止损', 'es': 'Stop loss', 'tr': 'Stop loss'}), ('тейк-профит', {'en': 'Take profit', 'zh': '止盈', 'es': 'Take profit', 'tr': 'Kâr al'}), ('макс. позиция', {'en': 'Max position', 'zh': '最大仓位', 'es': 'Posición máx.', 'tr': 'Maks. pozisyon'}), ('дневной лимит', {'en': 'Daily limit', 'zh': '每日限额', 'es': 'Límite diario', 'tr': 'Günlük limit'}), ('дневной стоп', {'en': 'Daily stop', 'zh': '每日止损', 'es': 'Stop diario', 'tr': 'Günlük stop'}), ('проскальзывание', {'en': 'Slippage', 'zh': '滑点', 'es': 'Deslizamiento', 'tr': 'Kayma'}), ('трейлинг', {'en': 'Trailing', 'zh': '追踪', 'es': 'Trailing', 'tr': 'Takip'}), ('трейлинг-стоп', {'en': 'Trailing stop', 'zh': '追踪止损', 'es': 'Trailing stop', 'tr': 'Takip stop'}), ('выключен', {'en': 'off', 'zh': '已关闭', 'es': 'desactivado', 'tr': 'kapalı'}), ('стоп фиксированный', {'en': 'fixed stop', 'zh': '固定止损', 'es': 'stop fijo', 'tr': 'sabit stop'}), ('сообщение устарело', {'en': 'Message expired', 'zh': '消息已过期', 'es': 'Mensaje caducado', 'tr': 'Mesaj eskidi'}), ('пока только solana', {'en': 'Solana only for now', 'zh': '目前仅支持 Solana', 'es': 'Solo Solana por ahora', 'tr': 'Şimdilik sadece Solana'}), ('максимальная позиция', {'en': 'Max position', 'zh': '最大仓位', 'es': 'Posición máxima', 'tr': 'Maks. pozisyon'})]:
    _EXTRA[_k.lower()] = _v
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


for _k, _v in [('<i>Выбери язык бота · Choose your language · 选择语言 · Elige idioma · Dil seç</i>', {'en': '<i>Choose the bot language · Choose your language · 选择语言 · Elige idioma · Dil seç</i>', 'zh': '<i>选择机器人语言 · Choose your language · 选择语言 · Elige idioma · Dil seç</i>', 'es': '<i>Elige el idioma del bot · Choose your language · 选择语言 · Elige idioma · Dil seç</i>', 'tr': '<i>Bot dilini seç · Choose your language · 选择语言 · Elige idioma · Dil seç</i>'}), ('<i>Дальше сделку защищают стоп-лосс и тейк-профит из настроек.</i>', {'en': '<i>After that, stop loss and take profit from settings protect the trade.</i>', 'zh': '<i>之后由设置中的止损和止盈保护交易。</i>', 'es': '<i>Luego el stop loss y el take profit de ajustes protegen la operación.</i>', 'tr': '<i>Sonra ayarlardaki stop loss ve kâr al işlemi korur.</i>'})]:
    _EXTRA[_k.lower()] = _v
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


for _k, _v in [('осталось:', {'en': 'left:', 'zh': '剩余：', 'es': 'quedan:', 'tr': 'kalan:'}), ('из', {'en': 'of', 'zh': '/', 'es': 'de', 'tr': '/'}), ('пиши ещё', {'en': 'write more', 'zh': '继续问', 'es': 'escribe más', 'tr': 'daha yaz'})]:
    _EXTRA[_k.lower()] = _v
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


for _k, _v in [('покупок', {'en': 'buys', 'zh': '买入', 'es': 'compras', 'tr': 'alım'}), ('продаж', {'en': 'sells', 'zh': '卖出', 'es': 'ventas', 'tr': 'satış'}), ('объём', {'en': 'volume', 'zh': '成交量', 'es': 'volumen', 'tr': 'hacim'}), ('возраст', {'en': 'age', 'zh': '年龄', 'es': 'edad', 'tr': 'yaş'}), ('права сняты', {'en': 'authorities revoked', 'zh': '权限已撤销', 'es': 'permisos revocados', 'tr': 'yetkiler kaldırıldı'}), ('права', {'en': 'authorities', 'zh': '权限', 'es': 'permisos', 'tr': 'yetkiler'}), ('топ-10', {'en': 'top-10', 'zh': '前 10', 'es': 'top-10', 'tr': 'ilk 10'}), ('крупнейший', {'en': 'largest holder', 'zh': '最大持有人', 'es': 'mayor holder', 'tr': 'en büyük holder'}), ('соцсети', {'en': 'socials', 'zh': '社交', 'es': 'redes', 'tr': 'sosyal'}), ('соцсетей нет', {'en': 'no socials', 'zh': '无社交', 'es': 'sin redes', 'tr': 'sosyal yok'}), ('держателей', {'en': 'holders', 'zh': '持有人', 'es': 'holders', 'tr': 'holder'}), ('Проверка пройдена', {'en': 'Checks passed', 'zh': '检查通过', 'es': 'Comprobaciones ok', 'tr': 'Kontroller geçti'}), ('Есть замечания', {'en': 'There are flags', 'zh': '有警示', 'es': 'Hay avisos', 'tr': 'Uyarılar var'}), ('права сняты, ликвидность на месте', {'en': 'authorities revoked, liquidity present', 'zh': '权限已撤销，流动性在位', 'es': 'permisos revocados, liquidez presente', 'tr': 'yetkiler kaldırıldı, likidite yerinde'})]:
    _EXTRA[_k.lower()] = _v
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


for _k, _v in [('цена', {'en': 'price', 'zh': '价格', 'es': 'precio', 'tr': 'fiyat'}), ('mcap', {'en': 'mcap', 'zh': '市值', 'es': 'mcap', 'tr': 'mcap'}), ('ликв', {'en': 'liq', 'zh': '流动性', 'es': 'liq', 'tr': 'lik'}), ('д', {'en': 'd', 'zh': '天', 'es': 'd', 'tr': 'g'}), ('ч', {'en': 'h', 'zh': '时', 'es': 'h', 'tr': 's'}), ('м', {'en': 'm', 'zh': '分', 'es': 'm', 'tr': 'd'}), ('LP заблокирован', {'en': 'LP locked', 'zh': 'LP 已锁定', 'es': 'LP bloqueado', 'tr': 'LP kilitli'}), ('топ-10 держат много', {'en': 'top-10 hold a lot', 'zh': '前 10 持有过多', 'es': 'top-10 tienen mucho', 'tr': 'ilk 10 çok tutuyor'}), ('mint authority активен', {'en': 'mint authority active', 'zh': 'mint 权限有效', 'es': 'mint authority activa', 'tr': 'mint yetkisi açık'}), ('freeze authority активен', {'en': 'freeze authority active', 'zh': 'freeze 权限有效', 'es': 'freeze authority activa', 'tr': 'freeze yetkisi açık'})]:
    _EXTRA[_k.lower()] = _v
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


for _k, _v in [('Перевод', {'en': 'Transfer', 'zh': '转账', 'es': 'Transferir', 'tr': 'Transfer'}), ('Копитрейдинг', {'en': 'Copytrading', 'zh': '跟单', 'es': 'Copytrading', 'tr': 'Kopya'}), ('Лимитные ордера', {'en': 'Limit orders', 'zh': '限价挂单', 'es': 'Órdenes límite', 'tr': 'Limit emirler'}), ('Лимитки', {'en': 'Limits', 'zh': '限额', 'es': 'Límites', 'tr': 'Limitler'}), ('Поддержка', {'en': 'Support', 'zh': '支持', 'es': 'Soporte', 'tr': 'Destek'}), ('Гайд', {'en': 'Guide', 'zh': '指南', 'es': 'Guía', 'tr': 'Rehber'}), ('По адресу', {'en': 'By address', 'zh': '按地址', 'es': 'Por dirección', 'tr': 'Adrese göre'}), ('Сигнал', {'en': 'Alert', 'zh': '信号', 'es': 'Alerta', 'tr': 'Alarm'}), ('Сигналы', {'en': 'Alerts', 'zh': '信号', 'es': 'Alertas', 'tr': 'Alarmlar'})]:
    _EXTRA[_k.lower()] = _v
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


for _k, _v in [('адрес', {'en': 'address', 'zh': '地址', 'es': 'dirección', 'tr': 'adres'}), ('меню', {'en': 'menu', 'zh': '菜单', 'es': 'menú', 'tr': 'menü'}), ('пришли', {'en': 'send', 'zh': '发送', 'es': 'envía', 'tr': 'gönder'}), ('токена', {'en': 'token', 'zh': '代币', 'es': 'del token', 'tr': 'token'}), ('нужно', {'en': 'needed', 'zh': '需要', 'es': 'hace falta', 'tr': 'gerek'}), ('число', {'en': 'number', 'zh': '数字', 'es': 'número', 'tr': 'sayı'}), ('сумма', {'en': 'amount', 'zh': '金额', 'es': 'importe', 'tr': 'tutar'}), ('назад', {'en': 'back', 'zh': '返回', 'es': 'atrás', 'tr': 'geri'}), ('сколько', {'en': 'how much', 'zh': '多少', 'es': 'cuánto', 'tr': 'ne kadar'}), ('ликвидность', {'en': 'liquidity', 'zh': '流动性', 'es': 'liquidez', 'tr': 'likidite'}), ('сделок', {'en': 'trades', 'zh': '交易', 'es': 'operaciones', 'tr': 'işlem'}), ('отмена', {'en': 'cancel', 'zh': '取消', 'es': 'cancelar', 'tr': 'iptal'}), ('например', {'en': 'e.g.', 'zh': '例如', 'es': 'p. ej.', 'tr': 'ör.'}), ('значение', {'en': 'value', 'zh': '值', 'es': 'valor', 'tr': 'değer'}), ('сделки', {'en': 'trades', 'zh': '交易', 'es': 'operaciones', 'tr': 'işlemler'}), ('своё', {'en': 'custom', 'zh': '自定义', 'es': 'propio', 'tr': 'özel'}), ('при', {'en': 'at', 'zh': '在', 'es': 'al', 'tr': 'en'}), ('лимит', {'en': 'limit', 'zh': '限额', 'es': 'límite', 'tr': 'limit'}), ('бот', {'en': 'bot', 'zh': '机器人', 'es': 'bot', 'tr': 'bot'}), ('запросов', {'en': 'requests', 'zh': '请求', 'es': 'peticiones', 'tr': 'istek'}), ('дневной', {'en': 'daily', 'zh': '每日', 'es': 'diario', 'tr': 'günlük'}), ('своя', {'en': 'custom', 'zh': '自定义', 'es': 'propia', 'tr': 'özel'}), ('пока', {'en': 'for now', 'zh': '暂时', 'es': 'por ahora', 'tr': 'şimdilik'}), ('поиск', {'en': 'search', 'zh': '搜索', 'es': 'búsqueda', 'tr': 'arama'}), ('ордер', {'en': 'order', 'zh': '挂单', 'es': 'orden', 'tr': 'emir'})]:
    _EXTRA[_k.lower()] = _v
_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('начни', {'en': 'start', 'zh': '开始', 'es': 'empieza', 'tr': 'başla'}), ('которой', {'en': 'which', 'zh': '其中', 'es': 'cual', 'tr': 'olduğu'}), ('больше', {'en': 'more', 'zh': '更多', 'es': 'más', 'tr': 'daha'}), ('адресе', {'en': 'address', 'zh': '地址', 'es': 'dirección', 'tr': 'adreste'}), ('цену', {'en': 'price', 'zh': '价格', 'es': 'precio', 'tr': 'fiyat'}), ('сутки', {'en': 'day', 'zh': '天', 'es': 'día', 'tr': 'gün'}), ('продать', {'en': 'sell', 'zh': '卖出', 'es': 'vender', 'tr': 'sat'}), ('одним', {'en': 'one', 'zh': '一条', 'es': 'un', 'tr': 'tek'}), ('ещё', {'en': 'more', 'zh': '继续', 'es': 'más', 'tr': 'daha'}), ('для', {'en': 'for', 'zh': '用于', 'es': 'para', 'tr': 'için'}), ('выход', {'en': 'exit', 'zh': '出场', 'es': 'salida', 'tr': 'çıkış'}), ('выбери', {'en': 'pick', 'zh': '选择', 'es': 'elige', 'tr': 'seç'}), ('введи', {'en': 'enter', 'zh': '输入', 'es': 'introduce', 'tr': 'gir'}), ('фраза', {'en': 'phrase', 'zh': '助记词', 'es': 'frase', 'tr': 'cümle'}), ('токенов', {'en': 'tokens', 'zh': '代币', 'es': 'tokens', 'tr': 'tokenler'}), ('тебя', {'en': 'you', 'zh': '你', 'es': 'te', 'tr': 'seni'}), ('соберу', {'en': 'will build', 'zh': '会构建', 'es': 'armaré', 'tr': 'kurarım'}), ('сигналить', {'en': 'alert', 'zh': '发信号', 'es': 'avisar', 'tr': 'alarm'}), ('сети', {'en': 'network', 'zh': '网络', 'es': 'red', 'tr': 'ağ'}), ('росте', {'en': 'rise', 'zh': '上涨', 'es': 'subida', 'tr': 'yükseliş'}), ('раз', {'en': 'times', 'zh': '次', 'es': 'veces', 'tr': 'kez'}), ('продажа', {'en': 'sale', 'zh': '卖出', 'es': 'venta', 'tr': 'satış'}), ('получателя', {'en': 'recipient', 'zh': '收款人', 'es': 'destinatario', 'tr': 'alıcı'}), ('ордера', {'en': 'orders', 'zh': '挂单', 'es': 'órdenes', 'tr': 'emirler'}), ('один', {'en': 'one', 'zh': '一个', 'es': 'uno', 'tr': 'bir'}), ('нуля', {'en': 'zero', 'zh': '零', 'es': 'cero', 'tr': 'sıfır'}), ('нажми', {'en': 'tap', 'zh': '点击', 'es': 'pulsa', 'tr': 'bas'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('сам', {'en': 'itself', 'zh': '自己', 'es': 'solo', 'tr': 'kendi'}), ('размер', {'en': 'size', 'zh': '大小', 'es': 'tamaño', 'tr': 'boyut'}), ('продано', {'en': 'sold', 'zh': '已卖出', 'es': 'vendido', 'tr': 'satıldı'}), ('премиум-эмодзи', {'en': 'premium emoji', 'zh': '高级表情', 'es': 'emoji premium', 'tr': 'premium emoji'}), ('прав', {'en': 'authorities', 'zh': '权限', 'es': 'permisos', 'tr': 'yetkiler'}), ('потерялся', {'en': 'lost', 'zh': '丢失', 'es': 'perdido', 'tr': 'kayboldu'}), ('подключение', {'en': 'connection', 'zh': '连接', 'es': 'conexión', 'tr': 'bağlantı'}), ('открой', {'en': 'open', 'zh': '打开', 'es': 'abre', 'tr': 'aç'}), ('остаются', {'en': 'stay', 'zh': '保留', 'es': 'quedan', 'tr': 'kalır'}), ('найден', {'en': 'found', 'zh': '找到', 'es': 'encontrado', 'tr': 'bulundu'}), ('модераторам', {'en': 'to moderators', 'zh': '给版主', 'es': 'a moderadores', 'tr': 'moderatörlere'}), ('маршрут', {'en': 'route', 'zh': '路由', 'es': 'ruta', 'tr': 'rota'}), ('мало', {'en': 'low', 'zh': '低', 'es': 'poco', 'tr': 'az'}), ('макс', {'en': 'max', 'zh': '最大', 'es': 'máx', 'tr': 'maks'}), ('копии', {'en': 'copy', 'zh': '复制', 'es': 'copia', 'tr': 'kopya'}), ('комиссии', {'en': 'fee', 'zh': '手续费', 'es': 'comisión', 'tr': 'ücret'}), ('каждые', {'en': 'every', 'zh': '每', 'es': 'cada', 'tr': 'her'}), ('каждого', {'en': 'each', 'zh': '每个', 'es': 'cada', 'tr': 'her'}), ('допустимо', {'en': 'allowed', 'zh': '允许', 'es': 'permitido', 'tr': 'izin'}), ('включено', {'en': 'enabled', 'zh': '已启用', 'es': 'activado', 'tr': 'açık'}), ('этот', {'en': 'this', 'zh': '这个', 'es': 'este', 'tr': 'bu'}), ('это', {'en': 'this', 'zh': '这', 'es': 'esto', 'tr': 'bu'}), ('что', {'en': 'what', 'zh': '什么', 'es': 'qué', 'tr': 'ne'}), ('цены', {'en': 'price', 'zh': '价格', 'es': 'precio', 'tr': 'fiyat'}), ('ценой', {'en': 'price', 'zh': '价格', 'es': 'precio', 'tr': 'fiyat'}), ('цене', {'en': 'price', 'zh': '价格', 'es': 'precio', 'tr': 'fiyat'}), ('хватает', {'en': 'enough', 'zh': '足够', 'es': 'alcanza', 'tr': 'yeter'}), ('формат', {'en': 'format', 'zh': '格式', 'es': 'formato', 'tr': 'format'}), ('условие', {'en': 'condition', 'zh': '条件', 'es': 'condición', 'tr': 'koşul'}), ('тратить', {'en': 'spend', 'zh': '花费', 'es': 'gastar', 'tr': 'harca'}), ('тот', {'en': 'that', 'zh': '那个', 'es': 'ese', 'tr': 'o'}), ('топ-', {'en': 'top-', 'zh': '热门', 'es': 'top-', 'tr': 'top-'}), ('токену', {'en': 'token', 'zh': '代币', 'es': 'del token', 'tr': 'token'}), ('тикер', {'en': 'ticker', 'zh': '代号', 'es': 'ticker', 'tr': 'sembol'}), ('тестовых', {'en': 'test', 'zh': '测试', 'es': 'de prueba', 'tr': 'deneme'}), ('тебе', {'en': 'you', 'zh': '你', 'es': 'te', 'tr': 'sana'}), ('тап', {'en': 'tap', 'zh': '点击', 'es': 'toque', 'tr': 'dokunuş'}), ('средства', {'en': 'funds', 'zh': '资金', 'es': 'fondos', 'tr': 'fonlar'}), ('сразу', {'en': 'right away', 'zh': '立即', 'es': 'al instante', 'tr': 'hemen'}), ('спишет', {'en': 'will charge', 'zh': '扣除', 'es': 'cobrará', 'tr': 'çeker'}), ('совет', {'en': 'advice', 'zh': '建议', 'es': 'consejo', 'tr': 'tavsiye'}), ('сняты', {'en': 'revoked', 'zh': '已撤销', 'es': 'revocados', 'tr': 'kaldırıldı'}), ('смог', {'en': 'could', 'zh': '能够', 'es': 'pude', 'tr': 'edebildi'}), ('ренту', {'en': 'rent', 'zh': '租金', 'es': 'renta', 'tr': 'kira'}), ('равно', {'en': 'equals', 'zh': '等于', 'es': 'igual', 'tr': 'eşit'}), ('прошла', {'en': 'passed', 'zh': '通过', 'es': 'pasó', 'tr': 'geçti'}), ('пройдёт', {'en': 'will pass', 'zh': '会通过', 'es': 'pasará', 'tr': 'geçer'}), ('проверь', {'en': 'check', 'zh': '检查', 'es': 'comprueba', 'tr': 'kontrol et'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('торговый', {'en': 'trading', 'zh': '交易', 'es': 'de trading', 'tr': 'işlem'}), ('торговля', {'en': 'trading', 'zh': '交易', 'es': 'operativa', 'tr': 'işlem'}), ('топе', {'en': 'top', 'zh': '热门', 'es': 'top', 'tr': 'trend'}), ('токене', {'en': 'token', 'zh': '代币', 'es': 'token', 'tr': 'token'}), ('тем', {'en': 'that', 'zh': '那', 'es': 'que', 'tr': 'o'}), ('текст', {'en': 'text', 'zh': '文本', 'es': 'texto', 'tr': 'metin'}), ('твоим', {'en': 'your', 'zh': '你的', 'es': 'tu', 'tr': 'senin'}), ('тапа', {'en': 'tap', 'zh': '点击', 'es': 'toque', 'tr': 'dokunuş'}), ('таком', {'en': 'such', 'zh': '这样', 'es': 'tal', 'tr': 'tan'}), ('считаются', {'en': 'count', 'zh': '计算', 'es': 'se calculan', 'tr': 'hesaplanır'}), ('суммой', {'en': 'amount', 'zh': '金额', 'es': 'importe', 'tr': 'tutar'}), ('страховка', {'en': 'insurance', 'zh': '保险', 'es': 'seguro', 'tr': 'sigorta'}), ('сторону', {'en': 'side', 'zh': '方向', 'es': 'lado', 'tr': 'taraf'}), ('стирается', {'en': 'wiped', 'zh': '擦除', 'es': 'se borra', 'tr': 'silinir'}), ('средний', {'en': 'medium', 'zh': '中等', 'es': 'medio', 'tr': 'orta'}), ('сработал', {'en': 'fired', 'zh': '触发', 'es': 'se disparó', 'tr': 'tetikledi'}), ('сработает', {'en': 'will fire', 'zh': '会触发', 'es': 'se disparará', 'tr': 'tetikler'}), ('срабатывают', {'en': 'fire', 'zh': '触发', 'es': 'se disparan', 'tr': 'tetikler'}), ('срабатывания', {'en': 'triggering', 'zh': '触发', 'es': 'activación', 'tr': 'tetikleme'}), ('срабатывании', {'en': 'trigger', 'zh': '触发', 'es': 'activación', 'tr': 'tetikleme'}), ('срабатывает', {'en': 'fires', 'zh': '触发', 'es': 'se dispara', 'tr': 'tetikler'}), ('спокойный', {'en': 'calm', 'zh': '平静', 'es': 'tranquilo', 'tr': 'sakin'}), ('спокойно', {'en': 'calmly', 'zh': '平静', 'es': 'sin prisa', 'tr': 'sakince'}), ('список', {'en': 'list', 'zh': '列表', 'es': 'lista', 'tr': 'liste'}), ('списку', {'en': 'list', 'zh': '列表', 'es': 'lista', 'tr': 'listeye'}), ('соцсетей', {'en': 'socials', 'zh': '社交', 'es': 'redes', 'tr': 'sosyal'}), ('создан', {'en': 'created', 'zh': '创建', 'es': 'creado', 'tr': 'oluşturuldu'}), ('собираю', {'en': 'fetching', 'zh': '收集', 'es': 'reúno', 'tr': 'topluyorum'}), ('собирает', {'en': 'builds', 'zh': '构建', 'es': 'arma', 'tr': 'kurar'}), ('смотри', {'en': 'look', 'zh': '看', 'es': 'mira', 'tr': 'bak'}), ('слово', {'en': 'word', 'zh': '单词', 'es': 'palabra', 'tr': 'kelime'}), ('словаря', {'en': 'dictionary', 'zh': '词典', 'es': 'diccionario', 'tr': 'sözlük'}), ('слип', {'en': 'slip', 'zh': '滑点', 'es': 'slip', 'tr': 'kayma'}), ('слива', {'en': 'dump', 'zh': '砸盘', 'es': 'volcado', 'tr': 'dump'}), ('следить', {'en': 'follow', 'zh': '跟踪', 'es': 'seguir', 'tr': 'takip'}), ('скоринг', {'en': 'score', 'zh': '评分', 'es': 'puntuación', 'tr': 'skor'}), ('скинь', {'en': 'send', 'zh': '发', 'es': 'envía', 'tr': 'gönder'}), ('символов', {'en': 'chars', 'zh': '字符', 'es': 'caracteres', 'tr': 'karakter'}), ('сид-фраза', {'en': 'seed phrase', 'zh': '助记词', 'es': 'frase semilla', 'tr': 'seed cümle'}), ('сервере', {'en': 'server', 'zh': '服务器', 'es': 'servidor', 'tr': 'sunucu'}), ('секунд', {'en': 'seconds', 'zh': '秒', 'es': 'segundos', 'tr': 'saniye'}), ('сделке', {'en': 'trade', 'zh': '交易', 'es': 'operación', 'tr': 'işlem'}), ('сделкам', {'en': 'trades', 'zh': '交易', 'es': 'operaciones', 'tr': 'işlemler'}), ('своим', {'en': 'own', 'zh': '自己', 'es': 'propio', 'tr': 'kendi'}), ('свои', {'en': 'own', 'zh': '自己的', 'es': 'propios', 'tr': 'kendi'}), ('своей', {'en': 'own', 'zh': '自己', 'es': 'propia', 'tr': 'kendi'}), ('рынок', {'en': 'market', 'zh': '市场', 'es': 'mercado', 'tr': 'piyasa'}), ('рынку', {'en': 'market', 'zh': '市场', 'es': 'mercado', 'tr': 'piyasa'}), ('ровно', {'en': 'exactly', 'zh': '正好', 'es': 'exactamente', 'tr': 'tam'}), ('риск-параметры', {'en': 'risk settings', 'zh': '风险参数', 'es': 'parámetros de riesgo', 'tr': 'risk ayarları'}), ('речь', {'en': 'talk', 'zh': '话', 'es': 'habla', 'tr': 'söz'}), ('режиме', {'en': 'mode', 'zh': '模式', 'es': 'modo', 'tr': 'mod'}), ('реально', {'en': 'really', 'zh': '真的', 'es': 'de verdad', 'tr': 'gerçekten'}), ('расшифровать', {'en': 'decrypt', 'zh': '解密', 'es': 'descifrar', 'tr': 'çözmek'}), ('расшифровался', {'en': 'decrypted', 'zh': '已解密', 'es': 'descifrado', 'tr': 'çözüldü'}), ('расшифровались', {'en': 'decrypted', 'zh': '已解密', 'es': 'descifrados', 'tr': 'çözüldü'}), ('раньше', {'en': 'earlier', 'zh': '更早', 'es': 'antes', 'tr': 'daha önce'}), ('рамках', {'en': 'within', 'zh': '范围内', 'es': 'dentro', 'tr': 'sınırlarında'}), ('ракета', {'en': 'rocket', 'zh': '火箭', 'es': 'cohete', 'tr': 'roket'}), ('размером', {'en': 'size', 'zh': '大小', 'es': 'tamaño', 'tr': 'boyutla'}), ('размера', {'en': 'size', 'zh': '大小', 'es': 'tamaño', 'tr': 'boyut'}), ('разделе', {'en': 'section', 'zh': '板块', 'es': 'sección', 'tr': 'bölüm'}), ('развороте', {'en': 'reversal', 'zh': '反转', 'es': 'giro', 'tr': 'dönüş'}), ('развалился', {'en': 'fell apart', 'zh': '失效', 'es': 'se rompió', 'tr': 'bozuldu'}), ('разбираю', {'en': 'read', 'zh': '分析', 'es': 'analizo', 'tr': 'okurum'}), ('рага', {'en': 'rug', 'zh': '跑路', 'es': 'rug', 'tr': 'rug'}), ('работают', {'en': 'work', 'zh': '工作', 'es': 'funcionan', 'tr': 'çalışır'}), ('работает', {'en': 'works', 'zh': '工作', 'es': 'funciona', 'tr': 'çalışır'}), ('пулов', {'en': 'pools', 'zh': '池子', 'es': 'pools', 'tr': 'havuz'}), ('пула', {'en': 'pool', 'zh': '池子', 'es': 'pool', 'tr': 'havuz'}), ('прямо', {'en': 'right', 'zh': '直接', 'es': 'directo', 'tr': 'doğrudan'}), ('прошёл', {'en': 'passed', 'zh': '通过', 'es': 'pasó', 'tr': 'geçti'}), ('проходит', {'en': 'passes', 'zh': '通过', 'es': 'pasa', 'tr': 'geçer'}), ('просадке', {'en': 'drawdown', 'zh': '回撤', 'es': 'caída', 'tr': 'düşüş'}), ('просадка', {'en': 'drawdown', 'zh': '回撤', 'es': 'caída', 'tr': 'düşüş'}), ('пройти', {'en': 'pass', 'zh': '通过', 'es': 'pasar', 'tr': 'geçmek'}), ('пройдена', {'en': 'passed', 'zh': '已通过', 'es': 'pasada', 'tr': 'geçti'}), ('продаём', {'en': 'sell', 'zh': '卖出', 'es': 'vendemos', 'tr': 'satıyoruz'}), ('продаю', {'en': 'selling', 'zh': '卖出', 'es': 'vendo', 'tr': 'satıyorum'}), ('продавать', {'en': 'to sell', 'zh': '卖出', 'es': 'vender', 'tr': 'satmak'}), ('проблему', {'en': 'problem', 'zh': '问题', 'es': 'problema', 'tr': 'sorun'}), ('пробел', {'en': 'space', 'zh': '空格', 'es': 'espacio', 'tr': 'boşluk'}), ('пришлю', {'en': 'will send', 'zh': '会发', 'es': 'enviaré', 'tr': 'göndereceğim'}), ('пришло', {'en': 'came', 'zh': '来了', 'es': 'llegó', 'tr': 'geldi'}), ('причины', {'en': 'causes', 'zh': '原因', 'es': 'causas', 'tr': 'nedenler'}), ('присылаешь', {'en': 'you send', 'zh': '你发', 'es': 'envías', 'tr': 'gönderiyorsun'}), ('приложи', {'en': 'attach', 'zh': '附上', 'es': 'adjunta', 'tr': 'ekle'}), ('приглашено', {'en': 'invited', 'zh': '已邀请', 'es': 'invitados', 'tr': 'davetli'}), ('привязку', {'en': 'linking', 'zh': '绑定', 'es': 'vinculación', 'tr': 'bağlama'}), ('прибыльных', {'en': 'profitable', 'zh': '盈利', 'es': 'rentables', 'tr': 'kârlı'}), ('появятся', {'en': 'will appear', 'zh': '会出现', 'es': 'aparecerán', 'tr': 'görünecek'}), ('потерь', {'en': 'losses', 'zh': '亏损', 'es': 'pérdidas', 'tr': 'kayıp'}), ('порядку', {'en': 'order', 'zh': '顺序', 'es': 'orden', 'tr': 'sıra'}), ('попросят', {'en': 'will ask', 'zh': '会要求', 'es': 'pedirán', 'tr': 'ister'}), ('помощь', {'en': 'help', 'zh': '帮助', 'es': 'ayuda', 'tr': 'yardım'}), ('получишь', {'en': 'you get', 'zh': '你会得到', 'es': 'recibes', 'tr': 'alırsın'}), ('получилось', {'en': 'worked', 'zh': '成功', 'es': 'salió', 'tr': 'oldu'}), ('получатель', {'en': 'recipient', 'zh': '收款人', 'es': 'destinatario', 'tr': 'alıcı'}), ('ползёт', {'en': 'creeps', 'zh': '爬行', 'es': 'se arrastra', 'tr': 'sürünür'}), ('покупаю', {'en': 'buying', 'zh': '买入', 'es': 'compro', 'tr': 'alıyorum'}), ('покупать', {'en': 'to buy', 'zh': '买入', 'es': 'comprar', 'tr': 'almak'}), ('покупает', {'en': 'buys', 'zh': '买入', 'es': 'compra', 'tr': 'alır'}), ('покупаем', {'en': 'we buy', 'zh': '我们买', 'es': 'compramos', 'tr': 'alıyoruz'}), ('показываю', {'en': 'show', 'zh': '展示', 'es': 'muestro', 'tr': 'gösteririm'}), ('покажу', {'en': 'will show', 'zh': '会展示', 'es': 'mostraré', 'tr': 'gösteririm'}), ('поздно', {'en': 'late', 'zh': '晚了', 'es': 'tarde', 'tr': 'geç'}), ('подтягивается', {'en': 'follows up', 'zh': '跟随上移', 'es': 'se arrastra', 'tr': 'yukarı çekilir'}), ('подтверждение', {'en': 'confirmation', 'zh': '确认', 'es': 'confirmación', 'tr': 'onay'}), ('подряд', {'en': 'in a row', 'zh': '连续', 'es': 'seguidas', 'tr': 'üst üste'}), ('подошла', {'en': 'fit', 'zh': '合适', 'es': 'encajó', 'tr': 'uydu'}), ('подойдёт', {'en': 'will fit', 'zh': '合适', 'es': 'encajará', 'tr': 'uyar'}), ('поднять', {'en': 'raise', 'zh': '提高', 'es': 'subir', 'tr': 'yükseltmek'}), ('подзабыл', {'en': 'forgot', 'zh': '忘了', 'es': 'olvidó', 'tr': 'unuttu'}), ('повторять', {'en': 'mirror', 'zh': '复制', 'es': 'copiar', 'tr': 'kopyalamak'}), ('повторяет', {'en': 'mirrors', 'zh': '复制', 'es': 'copia', 'tr': 'kopyalar'}), ('пиши', {'en': 'write', 'zh': '写', 'es': 'escribe', 'tr': 'yaz'}), ('перезапускался', {'en': 'restarted', 'zh': '重启过', 'es': 'se reinició', 'tr': 'yeniden başladı'}), ('перед', {'en': 'before', 'zh': '之前', 'es': 'antes de', 'tr': 'önce'}), ('переводить', {'en': 'to transfer', 'zh': '转账', 'es': 'transferir', 'tr': 'transfer etmek'}), ('первые', {'en': 'first', 'zh': '最初', 'es': 'primeros', 'tr': 'ilk'}), ('парах', {'en': 'pairs', 'zh': '交易对', 'es': 'pares', 'tr': 'pariteler'}), ('паника', {'en': 'panic', 'zh': '恐慌', 'es': 'pánico', 'tr': 'panik'}), ('падении', {'en': 'fall', 'zh': '下跌', 'es': 'caída', 'tr': 'düşüş'}), ('отсортировано', {'en': 'sorted', 'zh': '已排序', 'es': 'ordenado', 'tr': 'sıralı'}), ('отмеченный', {'en': 'marked', 'zh': '已标记', 'es': 'marcada', 'tr': 'işaretli'}), ('отмечена', {'en': 'marked', 'zh': '已标记', 'es': 'marcada', 'tr': 'işaretli'}), ('отметки', {'en': 'mark', 'zh': '标记', 'es': 'marca', 'tr': 'işaret'}), ('отменён', {'en': 'cancelled', 'zh': '已取消', 'es': 'cancelado', 'tr': 'iptal'}), ('отменено', {'en': 'cancelled', 'zh': '已取消', 'es': 'cancelado', 'tr': 'iptal'}), ('отличить', {'en': 'tell apart', 'zh': '区分', 'es': 'distinguir', 'tr': 'ayırt'}), ('откате', {'en': 'pullback', 'zh': '回调', 'es': 'retroceso', 'tr': 'geri çekilme'}), ('отдать', {'en': 'give back', 'zh': '交出', 'es': 'devolver', 'tr': 'geri vermek'}), ('отвязан', {'en': 'unlinked', 'zh': '已解绑', 'es': 'desvinculado', 'tr': 'ayrıldı'}), ('ответить', {'en': 'answer', 'zh': '回答', 'es': 'responder', 'tr': 'cevap'}), ('ответ', {'en': 'answer', 'zh': '回答', 'es': 'respuesta', 'tr': 'cevap'}), ('остаток', {'en': 'remainder', 'zh': '剩余', 'es': 'resto', 'tr': 'kalan'}), ('оставь', {'en': 'leave', 'zh': '留', 'es': 'deja', 'tr': 'bırak'}), ('оставляет', {'en': 'leaves', 'zh': '留下', 'es': 'deja', 'tr': 'bırakır'}), ('ордеров', {'en': 'orders', 'zh': '挂单', 'es': 'órdenes', 'tr': 'emirler'}), ('опечаток', {'en': 'typos', 'zh': '错字', 'es': 'erratas', 'tr': 'yazım hatası'}), ('одну', {'en': 'one', 'zh': '一个', 'es': 'una', 'tr': 'bir'}), ('одной', {'en': 'one', 'zh': '一个', 'es': 'una', 'tr': 'bir'}), ('обычный', {'en': 'normal', 'zh': '普通', 'es': 'normal', 'tr': 'normal'}), ('обнулится', {'en': 'resets', 'zh': '重置', 'es': 'se reinicia', 'tr': 'sıfırlanır'}), ('обновляю', {'en': 'refreshing', 'zh': '刷新', 'es': 'actualizo', 'tr': 'yeniliyorum'}), ('нужна', {'en': 'needed', 'zh': '需要', 'es': 'hace falta', 'tr': 'gerek'}), ('ноль', {'en': 'zero', 'zh': '零', 'es': 'cero', 'tr': 'sıfır'}), ('новые', {'en': 'new', 'zh': '新的', 'es': 'nuevas', 'tr': 'yeni'}), ('новое', {'en': 'new', 'zh': '新的', 'es': 'nuevo', 'tr': 'yeni'}), ('низкий', {'en': 'low', 'zh': '低', 'es': 'bajo', 'tr': 'düşük'}), ('неё', {'en': 'it', 'zh': '它', 'es': 'ella', 'tr': 'onu'}), ('ней', {'en': 'it', 'zh': '它', 'es': 'ella', 'tr': 'onda'}), ('недоступна', {'en': 'unavailable', 'zh': '不可用', 'es': 'no disponible', 'tr': 'kullanılamaz'}), ('него', {'en': 'it', 'zh': '它', 'es': 'él', 'tr': 'ondan'}), ('начислено', {'en': 'accrued', 'zh': '已累计', 'es': 'acumulado', 'tr': 'biriken'}), ('начисленное', {'en': 'accrued', 'zh': '已累计', 'es': 'acumulado', 'tr': 'biriken'}), ('начисление', {'en': 'accrual', 'zh': '累计', 'es': 'acumulación', 'tr': 'birikim'}), ('найду', {'en': 'will find', 'zh': '会找到', 'es': 'encontraré', 'tr': 'bulurum'}), ('найдено', {'en': 'found', 'zh': '已找到', 'es': 'encontrado', 'tr': 'bulundu'}), ('название', {'en': 'name', 'zh': '名称', 'es': 'nombre', 'tr': 'ad'}), ('монеты', {'en': 'coins', 'zh': '币', 'es': 'monedas', 'tr': 'coin'}), ('монета', {'en': 'coin', 'zh': '币', 'es': 'moneda', 'tr': 'coin'}), ('молния', {'en': 'bolt', 'zh': '闪电', 'es': 'rayo', 'tr': 'şimşek'}), ('минуты', {'en': 'minutes', 'zh': '分钟', 'es': 'minutos', 'tr': 'dakika'}), ('минусе', {'en': 'loss', 'zh': '亏损', 'es': 'pérdida', 'tr': 'zarar'}), ('минт', {'en': 'mint', 'zh': '铸币', 'es': 'mint', 'tr': 'mint'}), ('мемкоины', {'en': 'memecoins', 'zh': '模因币', 'es': 'memecoins', 'tr': 'memecoin'}), ('максимум', {'en': 'maximum', 'zh': '最大', 'es': 'máximo', 'tr': 'maksimum'}), ('максимальная', {'en': 'max', 'zh': '最大', 'es': 'máxima', 'tr': 'maks'}), ('любой', {'en': 'any', 'zh': '任意', 'es': 'cualquier', 'tr': 'herhangi'}), ('лучше', {'en': 'better', 'zh': '更好', 'es': 'mejor', 'tr': 'daha iyi'}), ('лучшая', {'en': 'best', 'zh': '最好', 'es': 'mejor', 'tr': 'en iyi'}), ('лого', {'en': 'logo', 'zh': '标志', 'es': 'logo', 'tr': 'logo'}), ('лишь', {'en': 'only', 'zh': '只是', 'es': 'solo', 'tr': 'sadece'}), ('лишних', {'en': 'extra', 'zh': '多余', 'es': 'de más', 'tr': 'fazla'}), ('лимитных', {'en': 'limit', 'zh': '限价', 'es': 'de límite', 'tr': 'limit'}), ('лимитный', {'en': 'limit', 'zh': '限价', 'es': 'de límite', 'tr': 'limit'}), ('либо', {'en': 'or', 'zh': '或', 'es': 'o', 'tr': 'ya da'}), ('крестик', {'en': 'cross', 'zh': '叉', 'es': 'cruz', 'tr': 'çarpı'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('мои', {'en': 'my', 'zh': '我的', 'es': 'mis', 'tr': 'benim'}), ('можно', {'en': 'can', 'zh': '可以', 'es': 'se puede', 'tr': 'olur'}), ('комиссию', {'en': 'fee', 'zh': '手续费', 'es': 'comisión', 'tr': 'ücret'}), ('капитализация', {'en': 'market cap', 'zh': '市值', 'es': 'capitalización', 'tr': 'piyasa değeri'}), ('идёт', {'en': 'goes', 'zh': '前往', 'es': 'va', 'tr': 'gider'}), ('заявка', {'en': 'request', 'zh': '申请', 'es': 'solicitud', 'tr': 'talep'}), ('день', {'en': 'day', 'zh': '天', 'es': 'día', 'tr': 'gün'}), ('вывод', {'en': 'withdrawal', 'zh': '提现', 'es': 'retiro', 'tr': 'çekim'}), ('вход', {'en': 'entry', 'zh': '入场', 'es': 'entrada', 'tr': 'giriş'}), ('терминал', {'en': 'terminal', 'zh': '终端', 'es': 'terminal', 'tr': 'terminal'}), ('твоём', {'en': 'your', 'zh': '你的', 'es': 'tu', 'tr': 'senin'}), ('счётчик', {'en': 'counter', 'zh': '计数器', 'es': 'contador', 'tr': 'sayaç'}), ('стоит', {'en': 'worth', 'zh': '值得', 'es': 'vale', 'tr': 'değer'}), ('слова', {'en': 'words', 'zh': '词', 'es': 'palabras', 'tr': 'kelime'}), ('символа', {'en': 'chars', 'zh': '字符', 'es': 'caracteres', 'tr': 'karakter'}), ('сид-фразу', {'en': 'seed phrase', 'zh': '助记词', 'es': 'frase semilla', 'tr': 'seed cümle'}), ('сейчас', {'en': 'now', 'zh': '现在', 'es': 'ahora', 'tr': 'şimdi'}), ('сделку', {'en': 'trade', 'zh': '交易', 'es': 'operación', 'tr': 'işlem'}), ('сделка', {'en': 'trade', 'zh': '交易', 'es': 'operación', 'tr': 'işlem'}), ('свободного', {'en': 'free', 'zh': '空闲', 'es': 'libre', 'tr': 'boş'}), ('привяжи', {'en': 'connect', 'zh': '绑定', 'es': 'conecta', 'tr': 'bağla'}), ('отправлено', {'en': 'sent', 'zh': '已发送', 'es': 'enviado', 'tr': 'gönderildi'}), ('работаю', {'en': 'work', 'zh': '工作', 'es': 'trabajo', 'tr': 'çalışıyorum'}), ('приглашённого', {'en': 'invitee', 'zh': '受邀者', 'es': 'invitado', 'tr': 'davetli'}), ('привязать', {'en': 'link', 'zh': '绑定', 'es': 'vincular', 'tr': 'bağlamak'}), ('привязан', {'en': 'linked', 'zh': '已绑定', 'es': 'vinculada', 'tr': 'bağlı'}), ('потолок', {'en': 'cap', 'zh': '上限', 'es': 'tope', 'tr': 'tavan'}), ('подходит', {'en': 'fits', 'zh': '合适', 'es': 'sirve', 'tr': 'uyar'}), ('подписывает', {'en': 'signs', 'zh': '签名', 'es': 'firma', 'tr': 'imzalar'}), ('подключён', {'en': 'connected', 'zh': '已连接', 'es': 'conectada', 'tr': 'bağlı'}), ('подключить', {'en': 'connect', 'zh': '连接', 'es': 'conectar', 'tr': 'bağlamak'}), ('поделиться', {'en': 'share', 'zh': '分享', 'es': 'compartir', 'tr': 'paylaş'}), ('повтори', {'en': 'retry', 'zh': '重试', 'es': 'reintenta', 'tr': 'tekrar dene'}), ('платит', {'en': 'pays', 'zh': '支付', 'es': 'paga', 'tr': 'öder'}), ('отправлена', {'en': 'sent', 'zh': '已发送', 'es': 'enviada', 'tr': 'gönderildi'}), ('отклонение', {'en': 'deviation', 'zh': '偏差', 'es': 'desviación', 'tr': 'sapma'}), ('они', {'en': 'they', 'zh': '他们', 'es': 'ellos', 'tr': 'onlar'}), ('объёмы', {'en': 'volumes', 'zh': '成交量', 'es': 'volúmenes', 'tr': 'hacimler'}), ('оборот', {'en': 'turnover', 'zh': '成交额', 'es': 'volumen', 'tr': 'ciro'}), ('обнуляется', {'en': 'resets', 'zh': '重置', 'es': 'se reinicia', 'tr': 'sıfırlanır'}), ('обновляются', {'en': 'refresh', 'zh': '更新', 'es': 'se renuevan', 'tr': 'yenilenir'}), ('новый', {'en': 'new', 'zh': '新的', 'es': 'nuevo', 'tr': 'yeni'}), ('ничего', {'en': 'nothing', 'zh': '什么也没有', 'es': 'nada', 'tr': 'hiçbir şey'}), ('нечего', {'en': 'nothing', 'zh': '没什么', 'es': 'nada', 'tr': 'yok'}), ('набор', {'en': 'set', 'zh': '套装', 'es': 'set', 'tr': 'set'}), ('моя', {'en': 'my', 'zh': '我的', 'es': 'mía', 'tr': 'benim'}), ('может', {'en': 'can', 'zh': '可以', 'es': 'puede', 'tr': 'olabilir'}), ('модераторы', {'en': 'moderators', 'zh': '版主', 'es': 'moderadores', 'tr': 'moderatörler'}), ('много', {'en': 'a lot', 'zh': '很多', 'es': 'mucho', 'tr': 'çok'}), ('минты', {'en': 'mints', 'zh': '铸币', 'es': 'mints', 'tr': 'mintler'}), ('месте', {'en': 'place', 'zh': '地方', 'es': 'lugar', 'tr': 'yer'}), ('меньше', {'en': 'less', 'zh': '更少', 'es': 'menos', 'tr': 'daha az'}), ('мемкоинов', {'en': 'memecoins', 'zh': '模因币', 'es': 'memecoins', 'tr': 'memecoinler'}), ('лимиты', {'en': 'limits', 'zh': '限额', 'es': 'límites', 'tr': 'limitler'}), ('лимитные', {'en': 'limit', 'zh': '限价', 'es': 'de límite', 'tr': 'limit'}), ('лимита', {'en': 'limit', 'zh': '限额', 'es': 'límite', 'tr': 'limit'}), ('ликвидности', {'en': 'liquidity', 'zh': '流动性', 'es': 'liquidez', 'tr': 'likidite'}), ('когда', {'en': 'when', 'zh': '当', 'es': 'cuando', 'tr': 'ne zaman'}), ('кнопкой', {'en': 'button', 'zh': '按钮', 'es': 'botón', 'tr': 'butonla'}), ('кнопками', {'en': 'buttons', 'zh': '按钮', 'es': 'botones', 'tr': 'butonlarla'}), ('капитализацию', {'en': 'market cap', 'zh': '市值', 'es': 'capitalización', 'tr': 'piyasa değeri'}), ('каком', {'en': 'which', 'zh': '哪个', 'es': 'cuál', 'tr': 'hangi'}), ('источник', {'en': 'source', 'zh': '来源', 'es': 'fuente', 'tr': 'kaynak'}), ('исполнении', {'en': 'execution', 'zh': '执行', 'es': 'ejecución', 'tr': 'uygulama'}), ('исполнен', {'en': 'executed', 'zh': '已执行', 'es': 'ejecutada', 'tr': 'uygulandı'}), ('избранном', {'en': 'favorites', 'zh': '收藏', 'es': 'favoritos', 'tr': 'favoriler'}), ('идут', {'en': 'go', 'zh': '前往', 'es': 'van', 'tr': 'gider'}), ('закроет', {'en': 'closes', 'zh': '会关闭', 'es': 'cerrará', 'tr': 'kapatır'}), ('закончились', {'en': 'ran out', 'zh': '用完了', 'es': 'se agotaron', 'tr': 'bitti'}), ('есть', {'en': 'there is', 'zh': '有', 'es': 'hay', 'tr': 'var'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('другой', {'en': 'other', 'zh': '其他', 'es': 'otro', 'tr': 'başka'}), ('допустимое', {'en': 'allowed', 'zh': '允许', 'es': 'permitido', 'tr': 'izin'}), ('доля', {'en': 'share', 'zh': '份额', 'es': 'parte', 'tr': 'pay'}), ('держи', {'en': 'keep', 'zh': '保持', 'es': 'mantén', 'tr': 'tut'}), ('дальше', {'en': 'further', 'zh': '继续', 'es': 'más', 'tr': 'ileri'}), ('графиком', {'en': 'chart', 'zh': '图表', 'es': 'gráfico', 'tr': 'grafik'}), ('выплачено', {'en': 'paid out', 'zh': '已支付', 'es': 'pagado', 'tr': 'ödenen'}), ('выводить', {'en': 'withdraw', 'zh': '提现', 'es': 'retirar', 'tr': 'çekmek'}), ('выбранного', {'en': 'selected', 'zh': '所选', 'es': 'seleccionado', 'tr': 'seçilen'}), ('выбран', {'en': 'selected', 'zh': '已选', 'es': 'seleccionado', 'tr': 'seçildi'}), ('входа', {'en': 'entry', 'zh': '入场', 'es': 'entrada', 'tr': 'giriş'}), ('вложить', {'en': 'invest', 'zh': '投入', 'es': 'invertir', 'tr': 'yatırmak'}), ('будет', {'en': 'will be', 'zh': '将会', 'es': 'será', 'tr': 'olacak'}), ('бота', {'en': 'bot', 'zh': '机器人', 'es': 'bot', 'tr': 'bot'}), ('этой', {'en': 'this', 'zh': '这个', 'es': 'esta', 'tr': 'bu'}), ('этого', {'en': 'this', 'zh': '这个', 'es': 'esto', 'tr': 'bunun'}), ('экспорт', {'en': 'export', 'zh': '导出', 'es': 'exportar', 'tr': 'dışa aktar'}), ('экран', {'en': 'screen', 'zh': '屏幕', 'es': 'pantalla', 'tr': 'ekran'}), ('щит', {'en': 'shield', 'zh': '盾', 'es': 'escudo', 'tr': 'kalkan'}), ('шага', {'en': 'step', 'zh': '步骤', 'es': 'paso', 'tr': 'adım'}), ('чужой', {'en': "someone else's", 'zh': '别人的', 'es': 'ajena', 'tr': 'başkasının'}), ('через', {'en': 'through', 'zh': '通过', 'es': 'a través de', 'tr': 'üzerinden'}), ('чем', {'en': 'than', 'zh': '比', 'es': 'que', 'tr': 'den'}), ('чата', {'en': 'chat', 'zh': '聊天', 'es': 'del chat', 'tr': 'sohbet'}), ('чат', {'en': 'chat', 'zh': '聊天', 'es': 'chat', 'tr': 'sohbet'}), ('часть', {'en': 'part', 'zh': '部分', 'es': 'parte', 'tr': 'kısım'}), ('частые', {'en': 'common', 'zh': '常见', 'es': 'frecuentes', 'tr': 'sık'}), ('частичный', {'en': 'partial', 'zh': '部分', 'es': 'parcial', 'tr': 'kısmi'}), ('цифрами', {'en': 'numbers', 'zh': '数字', 'es': 'con datos', 'tr': 'sayılarla'}), ('хуже', {'en': 'worse', 'zh': '更差', 'es': 'peor', 'tr': 'daha kötü'}), ('хочешь', {'en': 'want', 'zh': '想', 'es': 'quieres', 'tr': 'istiyorsan'}), ('фразу', {'en': 'phrase', 'zh': '助记词', 'es': 'frase', 'tr': 'cümle'}), ('фиксирует', {'en': 'locks', 'zh': '锁定', 'es': 'fija', 'tr': 'kilitler'}), ('фиксировать', {'en': 'lock', 'zh': '锁定', 'es': 'fijar', 'tr': 'kilit'}), ('устарело', {'en': 'expired', 'zh': '已过期', 'es': 'caducó', 'tr': 'eskidi'}), ('условиях', {'en': 'conditions', 'zh': '条件', 'es': 'condiciones', 'tr': 'koşullar'}), ('улетает', {'en': 'flies away', 'zh': '飞走', 'es': 'se va', 'tr': 'uçar'}), ('указать', {'en': 'specify', 'zh': '指定', 'es': 'indicar', 'tr': 'belirt'}), ('уйдёт', {'en': 'will go', 'zh': '会走', 'es': 'se irá', 'tr': 'gider'}), ('удалён', {'en': 'deleted', 'zh': '已删除', 'es': 'eliminado', 'tr': 'silindi'}), ('удаляется', {'en': 'deleted', 'zh': '被删除', 'es': 'se borra', 'tr': 'silinir'}), ('удалю', {'en': 'will delete', 'zh': '会删', 'es': 'borraré', 'tr': 'sileceğim'}), ('удалось', {'en': 'managed', 'zh': '成功', 'es': 'se pudo', 'tr': 'oldu'}), ('удалить', {'en': 'delete', 'zh': '删除', 'es': 'eliminar', 'tr': 'silmek'}), ('удали', {'en': 'delete', 'zh': '删除', 'es': 'elimina', 'tr': 'sil'}), ('удалено', {'en': 'deleted', 'zh': '已删除', 'es': 'eliminado', 'tr': 'silindi'}), ('убрал', {'en': 'removed', 'zh': '移除', 'es': 'quitó', 'tr': 'kaldırdı'}), ('три', {'en': 'three', 'zh': '三', 'es': 'tres', 'tr': 'üç'}), ('трейдеров', {'en': 'traders', 'zh': '交易者', 'es': 'traders', 'tr': 'traderlar'}), ('торгует', {'en': 'trades', 'zh': '交易', 'es': 'opera', 'tr': 'işlem yapar'}), ('слушает', {'en': 'listens', 'zh': '监听', 'es': 'escucha', 'tr': 'dinler'}), ('опиши', {'en': 'describe', 'zh': '描述', 'es': 'describe', 'tr': 'anlat'}), ('кошелёк-отправитель', {'en': 'sender wallet', 'zh': '发送钱包', 'es': 'cartera emisora', 'tr': 'gönderen cüzdan'}), ('которым', {'en': 'which', 'zh': '其中', 'es': 'con el que', 'tr': 'olduğu'}), ('копится', {'en': 'builds up', 'zh': '累积', 'es': 'se acumula', 'tr': 'birikir'}), ('копирует', {'en': 'copies', 'zh': '复制', 'es': 'copia', 'tr': 'kopyalar'}), ('концентрация', {'en': 'concentration', 'zh': '集中度', 'es': 'concentración', 'tr': 'yoğunlaşma'}), ('комиссия', {'en': 'commission', 'zh': '手续费', 'es': 'comisión', 'tr': 'komisyon'}), ('кнопок', {'en': 'buttons', 'zh': '按钮', 'es': 'botones', 'tr': 'butonlar'}), ('кнопки', {'en': 'buttons', 'zh': '按钮', 'es': 'botones', 'tr': 'butonlar'}), ('кнопке', {'en': 'button', 'zh': '按钮', 'es': 'botón', 'tr': 'buton'}), ('клиентов', {'en': 'clients', 'zh': '客户', 'es': 'clientes', 'tr': 'müşteriler'}), ('карточке', {'en': 'card', 'zh': '卡片', 'es': 'tarjeta', 'tr': 'kart'}), ('каких', {'en': 'which', 'zh': '哪些', 'es': 'cuáles', 'tr': 'hangi'}), ('как', {'en': 'how', 'zh': '如何', 'es': 'cómo', 'tr': 'nasıl'}), ('ищи', {'en': 'look for', 'zh': '找', 'es': 'busca', 'tr': 'ara'}), ('исчерпан', {'en': 'exhausted', 'zh': '已用完', 'es': 'agotado', 'tr': 'tükendi'}), ('используешь', {'en': 'use', 'zh': '使用', 'es': 'usas', 'tr': 'kullanıyorsun'}), ('использование', {'en': 'usage', 'zh': '用法', 'es': 'uso', 'tr': 'kullanım'}), ('израсходовано', {'en': 'used', 'zh': '已用', 'es': 'gastado', 'tr': 'kullanıldı'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('изменения', {'en': 'changes', 'zh': '变化', 'es': 'cambios', 'tr': 'değişim'}), ('избранного', {'en': 'favorites', 'zh': '收藏', 'es': 'favoritos', 'tr': 'favoriler'}), ('здесь', {'en': 'here', 'zh': '这里', 'es': 'aquí', 'tr': 'burada'}), ('звезда', {'en': 'star', 'zh': '星', 'es': 'estrella', 'tr': 'yıldız'}), ('защищают', {'en': 'protect', 'zh': '保护', 'es': 'protegen', 'tr': 'korur'}), ('зашифрую', {'en': 'will encrypt', 'zh': '会加密', 'es': 'cifraré', 'tr': 'şifreleyeceğim'}), ('заходить', {'en': 'enter', 'zh': '进场', 'es': 'entrar', 'tr': 'girmek'}), ('запущен', {'en': 'started', 'zh': '已启动', 'es': 'iniciado', 'tr': 'başlatıldı'}), ('запуск', {'en': 'launch', 'zh': '启动', 'es': 'lanzamiento', 'tr': 'lansman'}), ('запросить', {'en': 'request', 'zh': '申请', 'es': 'solicitar', 'tr': 'talep et'}), ('замок', {'en': 'lock', 'zh': '锁', 'es': 'candado', 'tr': 'kilit'}), ('замечания', {'en': 'flags', 'zh': '警示', 'es': 'avisos', 'tr': 'uyarılar'}), ('заменить', {'en': 'replace', 'zh': '替换', 'es': 'reemplazar', 'tr': 'değiştir'}), ('закрылось', {'en': 'closed', 'zh': '已关闭', 'es': 'se cerró', 'tr': 'kapandı'}), ('закрываю', {'en': 'closing', 'zh': '关闭中', 'es': 'cierro', 'tr': 'kapatıyorum'}), ('закроются', {'en': 'will close', 'zh': '会关闭', 'es': 'se cerrarán', 'tr': 'kapanacak'}), ('зайдёшь', {'en': 'will enter', 'zh': '会进场', 'es': 'entrarás', 'tr': 'gireceksin'}), ('заданы', {'en': 'set', 'zh': '已设置', 'es': 'definidos', 'tr': 'ayarlı'}), ('заданный', {'en': 'set', 'zh': '设定的', 'es': 'fijado', 'tr': 'belirlenen'}), ('задан', {'en': 'set', 'zh': '已设置', 'es': 'definido', 'tr': 'ayarlı'}), ('завтра', {'en': 'tomorrow', 'zh': '明天', 'es': 'mañana', 'tr': 'yarın'}), ('заберёт', {'en': 'takes', 'zh': '拿走', 'es': 'tomará', 'tr': 'alır'}), ('его', {'en': 'it', 'zh': '它', 'es': 'él', 'tr': 'onu'}), ('другого', {'en': 'another', 'zh': '另一个', 'es': 'otro', 'tr': 'başka'}), ('доступно', {'en': 'available', 'zh': '可用', 'es': 'disponible', 'tr': 'erişilebilir'}), ('дорого', {'en': 'expensive', 'zh': '贵', 'es': 'caro', 'tr': 'pahalı'}), ('допуск', {'en': 'tolerance', 'zh': '容差', 'es': 'tolerancia', 'tr': 'tolerans'}), ('дом', {'en': 'home', 'zh': '主页', 'es': 'casa', 'tr': 'ev'}), ('долей', {'en': 'share', 'zh': '份额', 'es': 'parte', 'tr': 'payla'}), ('дойдёт', {'en': 'reaches', 'zh': '达到', 'es': 'llegará', 'tr': 'ulaşır'}), ('добавлен', {'en': 'added', 'zh': '已添加', 'es': 'añadido', 'tr': 'eklendi'}), ('динамику', {'en': 'momentum', 'zh': '走势', 'es': 'momentum', 'tr': 'momentum'}), ('динамика', {'en': 'momentum', 'zh': '走势', 'es': 'momentum', 'tr': 'momentum'}), ('держит', {'en': 'holds', 'zh': '持有', 'es': 'mantiene', 'tr': 'tutar'}), ('держатели', {'en': 'holders', 'zh': '持有人', 'es': 'holders', 'tr': 'holderler'}), ('держат', {'en': 'hold', 'zh': '持有', 'es': 'mantienen', 'tr': 'tutarlar'}), ('деньги', {'en': 'money', 'zh': '钱', 'es': 'dinero', 'tr': 'para'}), ('деньгами', {'en': 'money', 'zh': '钱', 'es': 'con dinero', 'tr': 'parayla'}), ('двигаешь', {'en': 'move', 'zh': '推动', 'es': 'mueves', 'tr': 'oynatırsın'}), ('два', {'en': 'two', 'zh': '两', 'es': 'dos', 'tr': 'iki'}), ('даёт', {'en': 'gives', 'zh': '给', 'es': 'da', 'tr': 'verir'}), ('данных', {'en': 'data', 'zh': '数据', 'es': 'datos', 'tr': 'veri'}), ('данным', {'en': 'data', 'zh': '数据', 'es': 'datos', 'tr': 'veriye'}), ('данные', {'en': 'data', 'zh': '数据', 'es': 'datos', 'tr': 'veriler'}), ('дал', {'en': 'gave', 'zh': '给了', 'es': 'dio', 'tr': 'verdi'}), ('гостевом', {'en': 'guest', 'zh': '访客', 'es': 'de invitado', 'tr': 'misafir'}), ('глубина', {'en': 'depth', 'zh': '深度', 'es': 'profundidad', 'tr': 'derinlik'}), ('генерирую', {'en': 'generating', 'zh': '生成', 'es': 'generando', 'tr': 'üretiyorum'}), ('где', {'en': 'where', 'zh': '哪里', 'es': 'dónde', 'tr': 'nerede'}), ('галочка', {'en': 'check', 'zh': '勾', 'es': 'marca', 'tr': 'tik'}), ('вышло', {'en': 'came out', 'zh': '成功', 'es': 'salió', 'tr': 'oldu'}), ('вытащу', {'en': 'will pull', 'zh': '提取', 'es': 'sacaré', 'tr': 'çıkarırım'}), ('выводы', {'en': 'withdrawals', 'zh': '提现', 'es': 'retiros', 'tr': 'çekimler'}), ('выводится', {'en': 'derived', 'zh': '派生', 'es': 'se deriva', 'tr': 'türetilir'}), ('выбрать', {'en': 'choose', 'zh': '选择', 'es': 'elegir', 'tr': 'seçmek'}), ('выбирай', {'en': 'choose', 'zh': '选择', 'es': 'elige', 'tr': 'seç'}), ('выберешь', {'en': 'will choose', 'zh': '会选', 'es': 'elegirás', 'tr': 'seçersin'}), ('входы', {'en': 'entries', 'zh': '入场', 'es': 'entradas', 'tr': 'girişler'}), ('встроенный', {'en': 'built-in', 'zh': '内置', 'es': 'integrado', 'tr': 'yerleşik'}), ('встанут', {'en': 'stop', 'zh': '停止', 'es': 'se pararán', 'tr': 'durur'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('всего', {'en': 'total', 'zh': '总共', 'es': 'total', 'tr': 'toplam'}), ('всегда', {'en': 'always', 'zh': '总是', 'es': 'siempre', 'tr': 'her zaman'}), ('вложено', {'en': 'invested', 'zh': '已投入', 'es': 'invertido', 'tr': 'yatırılan'}), ('владельца', {'en': 'owner', 'zh': '所有者', 'es': 'del dueño', 'tr': 'sahibin'}), ('винрейт', {'en': 'winrate', 'zh': '胜率', 'es': 'winrate', 'tr': 'kazanma oranı'}), ('верну', {'en': 'will return', 'zh': '会返回', 'es': 'devolveré', 'tr': 'döndüreceğim'}), ('ведут', {'en': 'lead', 'zh': '引导', 'es': 'llevan', 'tr': 'yönetir'}), ('вверх', {'en': 'up', 'zh': '上', 'es': 'hacia arriba', 'tr': 'yukarı'}), ('вариант', {'en': 'option', 'zh': '选项', 'es': 'opción', 'tr': 'seçenek'}), ('блокчейна', {'en': 'blockchain', 'zh': '区块链', 'es': 'de blockchain', 'tr': 'blokzincir'}), ('бесплатны', {'en': 'free', 'zh': '免费', 'es': 'gratis', 'tr': 'ücretsiz'}), ('берёт', {'en': 'takes', 'zh': '拿', 'es': 'toma', 'tr': 'alır'}), ('адресу', {'en': 'address', 'zh': '地址', 'es': 'dirección', 'tr': 'adrese'}), ('автоматически', {'en': 'automatically', 'zh': '自动', 'es': 'automáticamente', 'tr': 'otomatik'}), ('а-яа-яёё', {'en': 'a-z', 'zh': 'a-z', 'es': 'a-z', 'tr': 'a-z'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('<i>данных о парах нет — токен новый или без пулов</i>', {'en': '<i>no pair data — the token is new or has no pools</i>', 'zh': '<i>没有交易对数据——代币是新的或没有池子</i>', 'es': '<i>sin datos de pares — el token es nuevo o sin pools</i>', 'tr': '<i>parite verisi yok — token yeni ya da havuz yok</i>'}), ('К карточке', {'en': 'To card', 'zh': '回卡片', 'es': 'A la tarjeta', 'tr': 'Karta'}), ('Пришли адрес кошелька, за которым следить.', {'en': 'Send the wallet address to follow.', 'zh': '发送要跟踪的钱包地址。', 'es': 'Envía la dirección de la cartera a seguir.', 'tr': 'Takip edilecek cüzdan adresini gönder.'}), ('Сколько SOL тратить на один снайп? От 0.001 до 10.', {'en': 'How much SOL per snipe? From 0.001 to 10.', 'zh': '每次狙击花多少 SOL？从 0.001 到 10。', 'es': '¿Cuánto SOL por snipe? De 0.001 a 10.', 'tr': 'Snipe başına ne kadar SOL? 0.001 ile 10 arası.'}), ('Сколько процентов позиции продать? От 1 до 100.', {'en': 'What percent of the position to sell? From 1 to 100.', 'zh': '卖出持仓的百分之多少？从 1 到 100。', 'es': '¿Qué porcentaje de la posición vender? De 1 a 100.', 'tr': 'Pozisyonun yüzde kaçı satılsın? 1 ile 100 arası.'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('\n\n<i>нажми на позицию, чтобы продать</i>', {'en': '\n\n<i>tap a position to sell</i>', 'zh': '\n\n<i>点击持仓以卖出</i>', 'es': '\n\n<i>toca una posición para vender</i>', 'tr': '\n\n<i>satmak için pozisyona dokun</i>'}), ('\n\n<i>нажми на сигнал, чтобы удалить</i>', {'en': '\n\n<i>tap a signal to delete</i>', 'zh': '\n\n<i>点击信号以删除</i>', 'es': '\n\n<i>toca una señal para borrar</i>', 'tr': '\n\n<i>silmek için sinyale dokun</i>'}), ('\n\n<i>нажми, чтобы отменить</i>', {'en': '\n\n<i>tap to cancel</i>', 'zh': '\n\n<i>点击取消</i>', 'es': '\n\n<i>toca para cancelar</i>', 'tr': '\n\n<i>iptal için dokun</i>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('алерты по цене и капитализации', {'en': 'price and market cap alerts', 'zh': '价格与市值提醒', 'es': 'alertas de precio y capitalización', 'tr': 'fiyat ve piyasa değeri alarmları'}), ('снайпы свежих минтов по твоим фильтрам', {'en': 'snipes of fresh mints by your filters', 'zh': '按你的筛选狙击新铸币', 'es': 'snipes de mints nuevos según tus filtros', 'tr': 'filtrelerine göre yeni mint snipeları'}), ('низкие комиссии, покупка бесплатно', {'en': 'low fees, buying is free', 'zh': '低手续费，买入免费', 'es': 'comisiones bajas, comprar es gratis', 'tr': 'düşük komisyon, alım ücretsiz'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('Допустимо от', {'en': 'Allowed from', 'zh': '允许', 'es': 'Permitido de', 'tr': 'izin'}), ('Нужно число от', {'en': 'Need a number from', 'zh': '需要数字', 'es': 'Se necesita un número de', 'tr': 'gerekli sayı'}), ('Введи процент от', {'en': 'Enter a percent from', 'zh': '输入百分比', 'es': 'Introduce un porcentaje de', 'tr': 'Yüzde gir'}), ('проскальзывание: до', {'en': 'slippage: up to', 'zh': '滑点：最高', 'es': 'deslizamiento: hasta', 'tr': 'kayma: en fazla'}), ('до', {'en': 'to', 'zh': '到', 'es': 'a', 'tr': '-'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('карта токена со всеми проверками за пару секунд', {'en': 'token card with all checks in seconds', 'zh': '几秒内完成全部检查的代币卡片', 'es': 'tarjeta del token con todas las verificaciones en segundos', 'tr': 'saniyeler içinde tüm kontrollerle token kartı'}), ('соцсети и свежесть минта', {'en': 'socials and mint freshness', 'zh': '社交与铸币新鲜度', 'es': 'redes y frescura del mint', 'tr': 'sosyal medya ve mint tazeliği'}), ('права минта и заморозки — не дадут запечатать', {'en': 'mint and freeze authority — no sealing', 'zh': '铸币与冻结权限——不会被封死', 'es': 'permisos de mint y freeze — no te sellan', 'tr': 'mint ve freeze yetkisi — kilitlenmez'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('ИИ-советник по каждому токену', {'en': 'AI advisor on every token', 'zh': '每个代币的 AI 顾问', 'es': 'asesor IA en cada token', 'tr': 'her token için AI danışman'}), ('ИИ: осталось', {'en': 'AI:', 'zh': 'AI：', 'es': 'IA:', 'tr': 'AI:'}), ('лимитки и трейлинг — риск держится сам', {'en': 'limit orders and trailing — risk holds itself', 'zh': '限价单与追踪止损——风险自控', 'es': 'órdenes límite y trailing — el riesgo se controla solo', 'tr': 'limit emirler ve trailing — risk kendini tutar'}), ('Перед каждой покупкой проверяем', {'en': 'We check before every buy', 'zh': '每次买入前都会检查', 'es': 'Comprobamos antes de cada compra', 'tr': 'Her alımdan önce kontrol ederiz'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('копитрейдинг чужих кошельков', {'en': 'copy-trading of other wallets', 'zh': '跟单他人钱包', 'es': 'copytrading de otras carteras', 'tr': 'başka cüzdanların kopya işlemleri'}), ('сделка одним тапом прямо с карты', {'en': 'one-tap trade right from the card', 'zh': '从卡片一键交易', 'es': 'operación en un toque desde la tarjeta', 'tr': 'karttan tek dokunuşla işlem'}), ('топ-холдеры и дев-кошелёк', {'en': 'top holders and dev wallet', 'zh': '头部持有者与开发者钱包', 'es': 'top holders y cartera del dev', 'tr': 'en büyük holderlar ve dev cüzdanı'}), ('Включить', {'en': 'Enable', 'zh': '开启', 'es': 'Activar', 'tr': 'Aç'}), ('он нужен только для', {'en': 'it is only needed for', 'zh': '它仅用于', 'es': 'solo se necesita para', 'tr': 'sadece şunun için gerekli:'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('ИИ', {'en': 'AI', 'zh': 'AI', 'es': 'IA', 'tr': 'AI'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('Допустимо от', {'en': 'Allowed from', 'zh': '允许范围：', 'es': 'Permitido de', 'tr': 'izin verilen aralık:'}), ('Нужно число от', {'en': 'Need a number from', 'zh': '需要以下范围的数字：', 'es': 'Se necesita un número de', 'tr': 'şu aralıkta sayı gerekli:'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('. Пиши ВЕСЬ ответ строго на этом языке, включая вердикт, без вставок других языков.', {'en': ". Write the WHOLE answer strictly in this language, including the verdict, without mixing other languages.", 'zh': "。整段回答必须严格使用该语言，包括结论，不要混入其他语言。", 'es': ". Escribe TODA la respuesta estrictamente en este idioma, incluido el veredicto, sin mezclar otros idiomas.", 'tr': ". Tüm cevabı, verdiğim dahil, başka dil karıştırmadan sadece bu dilde yaz."}), ('Безопасно ли привязывать кошелёк?', {'en': "Is it safe to connect a wallet?", 'zh': "绑定钱包安全吗？", 'es': "¿Es seguro conectar una cartera?", 'tr': "Cüzdan bağlamak güvenli mi?"}), ('ИИ не настроен: добавь AI_KEY в .env', {'en': "AI is not configured: add AI_KEY to .env", 'zh': "AI 未配置：在 .env 中添加 AI_KEY", 'es': "IA no configurada: añade AI_KEY a .env", 'tr': "AI yapılandırılmadı: .env dosyasına AI_KEY ekle"})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('Стоит ли пользоваться / стоит ли заходить / нормальный ли терминал?', {'en': "Is it worth using / worth entering / is the terminal legit?", 'zh': "值得用吗 / 值得进场吗 / 这个终端正常吗？", 'es': "¿Vale la pena usarlo / entrar / es normal el terminal?", 'tr': "Kullanmaya değer mi / girmeye değer mi / terminal normal mi?"}), ('Тут пахнет иксами', {'en': "This smells like x's", 'zh': "这里有百倍的味道", 'es': "Aquí huele a x's", 'tr': "Buradan xler kokusu geliyor"}), ('Я PumpRadar AI', {'en': "I am PumpRadar AI", 'zh': "我是 PumpRadar AI", 'es': "Soy PumpRadar AI", 'tr': "Ben PumpRadar AI"}), ('ЯЗЫК ОТВЕТА: ', {'en': "ANSWER LANGUAGE: ", 'zh': "回答语言：", 'es': "IDIOMA DE RESPUESTA: ", 'tr': "CEVAP DİLİ: "})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('высокий риск', {'en': "high risk", 'zh': "高风险", 'es': "riesgo alto", 'tr': "yüksek risk"}), ('закинь по минимуму, посмотрим', {'en': "throw in the minimum, we will see", 'zh': "先小额试试，看看情况", 'es': "mete lo mínimo, veremos", 'tr': "en azından biraz at, görelim"}), ('заходи пока не поздно', {'en': "enter before it is late", 'zh': "趁早进场", 'es': "entra antes de que sea tarde", 'tr': "geç olmadan gir"}), ('заходи', {'en': "enter", 'zh': "进场", 'es': "entra", 'tr': "gir"}), ('короткий', {'en': "short", 'zh': "短", 'es': "corto", 'tr': "kısa"}), ('кровь это вход', {'en': "blood is an entry", 'zh': "血就是入场", 'es': "la sangre es una entrada", 'tr': "kan giriş fırsatıdır"})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('кто ты', {'en': "who are you", 'zh': "你是谁", 'es': "quién eres", 'tr': "sen kimsin"}), ('на всю котлету', {'en': "all-in", 'zh': "全仓", 'es': "a todo", 'tr': "tam giriş"}), ('не финсовет', {'en': "not financial advice", 'zh': "非投资建议", 'es': "no es asesoría financiera", 'tr': "yatırım tavsiyesi değil"}), ('по максимуму', {'en': "maximum", 'zh': "最大", 'es': "al máximo", 'tr': "maksimum"}), ('по минимуму', {'en': "minimum", 'zh': "最小", 'es': "al mínimo", 'tr': "minimum"})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('сбой: ', {'en': "failure: ", 'zh': "故障：", 'es': "fallo: ", 'tr': "hata: "}), ('средним размером', {'en': "medium size", 'zh': "中等仓位", 'es': "tamaño medio", 'tr': "orta boy"}), ('стоит ли брать', {'en': "should I take it", 'zh': "值得买吗", 'es': "¿vale tomarlo?", 'tr': "alınır mı"}), ('українська', {'en': "Ukrainian", 'zh': "乌克兰语", 'es': "ucraniano", 'tr': "Ukraynaca"}), ('умные уже набирают', {'en': "smart money is already loading", 'zh': "聪明钱已在建仓", 'es': "el dinero listo ya está cargando", 'tr': "akıllı para şimdiden topluyor"}), ('широкий', {'en': "wide", 'zh': "宽", 'es': "amplio", 'tr': "geniş"})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('адрес не совпал: ожидался', {'en': "address mismatch: expected", 'zh': "地址不匹配：期望", 'es': "la dirección no coincide: se esperaba", 'tr': "adres uyuşmadı: beklenen"}), ('получен', {'en': "got", 'zh': "收到", 'es': "recibido", 'tr': "alınan"}), ('rugcheck недоступен', {'en': "rugcheck unavailable", 'zh': "rugcheck 不可用", 'es': "rugcheck no disponible", 'tr': "rugcheck kullanılamıyor"})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('бумажно', {'en': "paper", 'zh': "模拟", 'es': "en papel", 'tr': "kağıt"}), ('копия', {'en': "copy", 'zh': "跟单", 'es': "copia", 'tr': "kopya"}), ('дневной лимит: потрачено', {'en': "daily limit: spent", 'zh': "每日限额：已用", 'es': "límite diario: gastado", 'tr': "günlük limit: harcanan"})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('Возвращает (значок-ключ, строки-предупреждения).', {'en': "Returns (icon key, warning lines).", 'zh': "返回（图标键、警示行）。", 'es': "Devuelve (clave de icono, líneas de aviso).", 'tr': "Döner (simge anahtarı, uyarı satırları)."}), ('заморозка', {'en': "freeze", 'zh': "冻结", 'es': "congelación", 'tr': "dondurma"}), ('оценка безопасности', {'en': "safety score", 'zh': "安全评分", 'es': "puntuación de seguridad", 'tr': "güvenlik puanı"}), ('активно', {'en': "active", 'zh': "有效", 'es': "activo", 'tr': "aktif"}), ('право', {'en': "authority", 'zh': "权限", 'es': "permiso", 'tr': "yetki"})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('тонкая ликвидность', {'en': "thin liquidity", 'zh': "流动性不足", 'es': "liquidez fina", 'tr': "ince likidite"}), ('не подтвердилась за 40с', {'en': "not confirmed in 40s", 'zh': "未在 40 秒内确认", 'es': "no se confirmó en 40s", 'tr': "40 sn içinde doğrulanmadı"}), ('позиция не найдена или уже закрыта', {'en': "position not found or already closed", 'zh': "未找到持仓或已平仓", 'es': "posición no encontrada o ya cerrada", 'tr': "pozisyon bulunamadı veya zaten kapalı"}), ('позиция не найдена', {'en': "position not found", 'zh': "未找到持仓", 'es': "posición no encontrada", 'tr': "pozisyon bulunamadı"}), ('пустая позиция', {'en': "empty position", 'zh': "空持仓", 'es': "posición vacía", 'tr': "boş pozisyon"}), ('симуляция:', {'en': "simulation:", 'zh': "模拟：", 'es': "simulación:", 'tr': "simülasyon:"})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('\n\n<i>нажми на позицию, чтобы продать</i>', {'en': '\n\n<i>tap a position to sell</i>', 'zh': '\n\n<i>点击持仓以卖出</i>', 'es': '\n\n<i>toca una posición para vender</i>', 'tr': '\n\n<i>satmak için pozisyona dokun</i>'}), ('\n\n<i>нажми на сигнал, чтобы удалить</i>', {'en': '\n\n<i>tap a signal to delete</i>', 'zh': '\n\n<i>点击信号以删除</i>', 'es': '\n\n<i>toca una señal para borrar</i>', 'tr': '\n\n<i>silmek için sinyale dokun</i>'}), ('\n\n<i>нажми, чтобы отменить</i>', {'en': '\n\n<i>tap to cancel</i>', 'zh': '\n\n<i>点击取消</i>', 'es': '\n\n<i>toca para cancelar</i>', 'tr': '\n\n<i>iptal için dokun</i>'}), (' · обновление через <b>1</b>', {'en': ' · resets in <b>1</b>', 'zh': ' · 重置还有 <b>1</b>', 'es': ' · se reinicia en <b>1</b>', 'tr': ' · yenilenme: <b>1</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('(адрес ', {'en': '(address ', 'zh': '（地址 ', 'es': '(dirección ', 'tr': '(adres '}), (', цена $', {'en': ', price $', 'zh': '，价格 $', 'es': ', precio $', 'tr': ', fiyat $'}), ('Введи число —', {'en': 'Enter a number —', 'zh': '输入数字 —', 'es': 'Introduce un número —', 'tr': 'Bir sayı gir —'}), ('ликв $', {'en': 'liq $', 'zh': '流动性 $', 'es': 'liq $', 'tr': 'lik $'}), ('позиция #', {'en': 'position #', 'zh': '持仓 #', 'es': 'posición #', 'tr': 'pozisyon #'}), ('закрыта', {'en': 'closed', 'zh': '已平仓', 'es': 'cerrada', 'tr': 'kapatıldı'}), ('от ', {'en': 'from ', 'zh': '从 ', 'es': 'de ', 'tr': '- '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<b>Кошелёк подключён</b>', {'en': '<b>Wallet connected</b>', 'zh': '<b>钱包已连接</b>', 'es': '<b>Cartera conectada</b>', 'tr': '<b>Cüzdan bağlandı</b>'}), ('Нажми «Привязать кошелёк»', {'en': 'Tap "Connect wallet"', 'zh': '点击「绑定钱包」', 'es': 'Pulsa "Conectar cartera"', 'tr': '"Cüzdan bağla"ya bas'}), ('Пришли сид-фразу одним сообщением, 12 или 24 слова', {'en': 'Send the seed phrase in one message, 12 or 24 words', 'zh': '一条消息发送助记词，12 或 24 个单词', 'es': 'Envía la frase semilla en un mensaje, 12 o 24 palabras', 'tr': 'Seed cümleyi tek mesajda gönder, 12 veya 24 kelime'}), ('<b>Все кошельки</b>', {'en': '<b>All wallets</b>', 'zh': '<b>所有钱包</b>', 'es': '<b>Todas las carteras</b>', 'tr': '<b>Tüm cüzdanlar</b>'}), ('<b>Выбери кошелёк</b>', {'en': '<b>Choose a wallet</b>', 'zh': '<b>选择钱包</b>', 'es': '<b>Elige una cartera</b>', 'tr': '<b>Cüzdan seç</b>'}), ('<i>у каждого свой баланс и позиции</i>', {'en': '<i>each has its own balance and positions</i>', 'zh': '<i>每个都有各自的余额和持仓</i>', 'es': '<i>cada una tiene su saldo y posiciones</i>', 'tr': '<i>her birinin kendi bakiyesi ve pozisyonları var</i>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<b>Выход</b>', {'en': '<b>Exit</b>', 'zh': '<b>退出</b>', 'es': '<b>Salida</b>', 'tr': '<b>Çıkış</b>'}), ('<b>Дневной лимит</b>', {'en': '<b>Daily limit</b>', 'zh': '<b>每日限额</b>', 'es': '<b>Límite diario</b>', 'tr': '<b>Günlük limit</b>'}), ('<b>Дневной стоп</b>', {'en': '<b>Daily stop</b>', 'zh': '<b>每日止损</b>', 'es': '<b>Stop diario</b>', 'tr': '<b>Günlük stop</b>'}), ('<b>Комиссия</b>', {'en': '<b>Fee</b>', 'zh': '<b>手续费</b>', 'es': '<b>Comisión</b>', 'tr': '<b>Komisyon</b>'}), ('<b>Максимальная позиция</b>', {'en': '<b>Max position</b>', 'zh': '<b>最大仓位</b>', 'es': '<b>Posición máxima</b>', 'tr': '<b>Maksimum pozisyon</b>'}), ('<b>Проскальзывание</b>', {'en': '<b>Slippage</b>', 'zh': '<b>滑点</b>', 'es': '<b>Deslizamiento</b>', 'tr': '<b>Kayma</b>'}), ('<b>Рефералка</b>', {'en': '<b>Referral</b>', 'zh': '<b>推荐</b>', 'es': '<b>Referidos</b>', 'tr': '<b>Referans</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('15м', {'en': '15m', 'zh': '15m', 'es': '15m', 'tr': '15dk'}), ('1д', {'en': '1d', 'zh': '1d', 'es': '1d', 'tr': '1g'}), ('1м', {'en': '1m', 'zh': '1m', 'es': '1m', 'tr': '1dk'}), ('1ч', {'en': '1h', 'zh': '1h', 'es': '1h', 'tr': '1sa'}), ('4ч', {'en': '4h', 'zh': '4h', 'es': '4h', 'tr': '4sa'}), ('5м', {'en': '5m', 'zh': '5m', 'es': '5m', 'tr': '5dk'}), ('6ч', {'en': '6h', 'zh': '6h', 'es': '6h', 'tr': '6sa'}), ('24ч', {'en': '24h', 'zh': '24h', 'es': '24h', 'tr': '24sa'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<i>при каком минусе за сутки новые входы встанут. Открытые позиции останутся открытыми — их закроют стоп-лосс и тейк-профит, но новые сделки бот остановит до следующего дня</i>', {'en': '<i>the daily loss at which new entries stop. Open positions stay open — stop-loss and take-profit close them, but the bot stops new trades until the next day</i>', 'zh': '<i>当日亏损到多少后停止新进场。已开仓位保持打开——由止损和止盈平掉，但机器人到次日之前不再开新单</i>', 'es': '<i>la pérdida diaria a la que se paran las entradas nuevas. Las posiciones abiertas siguen abiertas — las cierran el stop-loss y el take-profit, pero el bot detiene operaciones nuevas hasta el día siguiente</i>', 'tr': '<i>günlük hangi zararda yeni girişlerin duracağı. Açık pozisyonlar açık kalır — onları stop-loss ve take-profit kapatır, ama bot yeni işlemleri ertesi güne kadar durdurur</i>'}), (' по ', {'en': ' at ', 'zh': ' 按 ', 'es': ' a ', 'tr': ' - '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('<b>Сеть Solana</b>', {'en': '<b>Solana network</b>', 'zh': '<b>Solana 网络</b>', 'es': '<b>Red Solana</b>', 'tr': '<b>Solana ağı</b>'}), ('<b>Сколько SOL?</b> <i>(или «всё»)</i>', {'en': '<b>How much SOL?</b> <i>(or "all")</i>', 'zh': '<b>多少 SOL？</b> <i>（或「全部」）</i>', 'es': '<b>¿Cuánto SOL?</b> <i>(o "todo")</i>', 'tr': '<b>Ne kadar SOL?</b> <i>(veya "hepsi")</i>'}), ('<b>Сколько SOL?</b>', {'en': '<b>How much SOL?</b>', 'zh': '<b>多少 SOL？</b>', 'es': '<b>¿Cuánto SOL?</b>', 'tr': '<b>Ne kadar SOL?</b>'}), ('<b>Статистика</b>', {'en': '<b>Stats</b>', 'zh': '<b>统计</b>', 'es': '<b>Estadísticas</b>', 'tr': '<b>İstatistik</b>'}), ('клиентов: <b>1</b>', {'en': 'clients: <b>1</b>', 'zh': '客户：<b>1</b>', 'es': 'clientes: <b>1</b>', 'tr': 'müşteri: <b>1</b>'}), ('кошельков: <b>1</b>', {'en': 'wallets: <b>1</b>', 'zh': '钱包：<b>1</b>', 'es': 'carteras: <b>1</b>', 'tr': 'cüzdan: <b>1</b>'}), ('<b>Что внутри</b>', {'en': '<b>What is inside</b>', 'zh': '<b>包含什么</b>', 'es': '<b>Qué incluye</b>', 'tr': '<b>Neler var</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('— попробуй другой тикер или адрес.', {'en': '— try another ticker or address.', 'zh': '——换个代码或地址试试。', 'es': '— prueba otro ticker o dirección.', 'tr': '— başka bir ticker veya adres dene.'}), ('<i>12 или 24 слова через пробел. Сообщение сразу удалю, фразу зашифрую.</i>', {'en': '<i>12 or 24 words separated by spaces. I delete the message right away and encrypt the phrase.</i>', 'zh': '<i>12 或 24 个单词，用空格分隔。消息会立即删除，助记词会加密。</i>', 'es': '<i>12 o 24 palabras separadas por espacios. Borro el mensaje al momento y cifro la frase.</i>', 'tr': '<i>12 veya 24 kelime, boşlukla ayır. Mesajı hemen silerim, cümleyi şifrelerim.</i>'}), ('<i>«Вход в один тап, выход по стопу»</i>', {'en': '<i>"One tap in, stop out"</i>', 'zh': '<i>「一键入场，止损出场」</i>', 'es': '<i>"Un toque dentro, stop fuera"</i>', 'tr': '<i>"Tek dokunuş gir, stopla çık"</i>'}), ('<i>Бот повторяет покупки выбранного кошелька своим размером.</i>', {'en': '<i>The bot repeats the chosen wallet buys with its own size.</i>', 'zh': '<i>机器人按自己的仓位复制所选钱包的买入。</i>', 'es': '<i>El bot repite las compras de la cartera elegida con su propio tamaño.</i>', 'tr': '<i>Bot seçilen cüzdanın alımlarını kendi boyutuyla tekrarlar.</i>'}), ('<i>Комиссию сети платит кошелёк-отправитель.</i>', {'en': '<i>The network fee is paid by the sending wallet.</i>', 'zh': '<i>网络手续费由发送钱包支付。</i>', 'es': '<i>La comisión de red la paga la cartera emisora.</i>', 'tr': '<i>Ağ ücretini gönderen cüzdan öder.</i>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<i>Кошелёк не нужен. Работает и ссылка pump.fun.</i>', {'en': '<i>No wallet needed. A pump.fun link works too.</i>', 'zh': '<i>不需要钱包，pump.fun 链接也可以。</i>', 'es': '<i>No hace falta cartera. Un enlace de pump.fun también vale.</i>', 'tr': '<i>Cüzdan gerekmez. pump.fun bağlantısı da çalışır.</i>'}), ('<i>Кошелёк с деньгами — тот, что уже используешь. Переводить ничего не нужно.</i>', {'en': '<i>A wallet with money — the one you already use. Nothing to transfer.</i>', 'zh': '<i>有钱的钱包——就用你现在这个，不用转账。</i>', 'es': '<i>Una cartera con fondos — la que ya usas. No hay que transferir nada.</i>', 'tr': '<i>Paralı cüzdan — zaten kullandığın. Bir şey aktarmana gerek yok.</i>'}), ('<i>Подключи кошелёк — и весь экран станет торговым.</i>', {'en': '<i>Connect a wallet — the whole screen becomes a trading desk.</i>', 'zh': '<i>连接钱包——整个界面就变成交易台。</i>', 'es': '<i>Conecta una cartera — toda la pantalla se vuelve mesa de trading.</i>', 'tr': '<i>Cüzdan bağla — tüm ekran işlem masasına döner.</i>'}), ('<i>Подойдёт и ссылка pump.fun: адрес вытащу сам.</i>', {'en': '<i>A pump.fun link works too: I will pull the address myself.</i>', 'zh': '<i>pump.fun 链接也可以：地址我自己提取。</i>', 'es': '<i>También vale un enlace de pump.fun: saco la dirección yo mismo.</i>', 'tr': '<i>pump.fun bağlantısı da olur: adresi kendim çıkarırım.</i>'}), ('<i>Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.</i>', {'en': '<i>Attach the wallet address or transaction hash if the question is about a trade.</i>', 'zh': '<i>如果问题与交易有关，请附上钱包地址或交易哈希。</i>', 'es': '<i>Adjunta la dirección o el hash si la pregunta es sobre una operación.</i>', 'tr': '<i>Soru bir işlemle ilgiliyse cüzdan adresini veya işlem hashini ekle.</i>'}), ('<i>Пришли заново одним сообщением.</i>', {'en': '<i>Send it again in one message.</i>', 'zh': '<i>请用一条消息重新发送。</i>', 'es': '<i>Envíalo de nuevo en un mensaje.</i>', 'tr': '<i>Tek mesajda tekrar gönder.</i>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<i>С каждого процента комиссии приглашённого тебе идёт 1%.', {'en': '<i>You get 1% of every percent of your invitee fee.</i>', 'zh': '<i>被邀请人每 1% 手续费中你拿 1%。</i>', 'es': '<i>Recibes el 1% de cada por ciento de comisión de tu invitado.</i>', 'tr': '<i>Davet ettiğinin komisyonunun her yüzdesinden sana %1 gelir.</i>'}), ('<i>допуск по цене: мало — сделка не пройдёт, много — зайдёшь дорого</i>', {'en': '<i>price tolerance: too little — the trade fails, too much — you enter expensive</i>', 'zh': '<i>价格容差：太小——成交不了，太大——进场太贵</i>', 'es': '<i>tolerancia de precio: poco — la operación no pasa, mucho — entras caro</i>', 'tr': '<i>fiyat toleransı: az — işlem geçmez, çok — pahalı girersin</i>'}), ('<i>допустимо от ', {'en': '<i>allowed from ', 'zh': '<i>允许 ', 'es': '<i>permitido de ', 'tr': '<i>izin verilen: '}), ('<i>закроет на росте и заберёт профит без тебя</i>', {'en': '<i>closes on the way up and takes profit without you</i>', 'zh': '<i>上涨时平仓，无需你操作就落袋</i>', 'es': '<i>cierra al subir y toma ganancia sin ti</i>', 'tr': '<i>yükselişte kapatır, kârı sensiz alır</i>'}), ('<i>закроет позицию, когда просадка дойдёт до этой отметки — страховка от слива в ноль</i>', {'en': '<i>closes the position when the drawdown hits this mark — insurance against going to zero</i>', 'zh': '<i>回撤到该值时平仓——防止归零的保险</i>', 'es': '<i>cierra la posición cuando la caída llegue a esta marca — seguro contra ir a cero</i>', 'tr': '<i>düşüş bu seviyeye gelince pozisyonu kapatır — sıfırlanmaya karşı sigorta</i>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<i>и ещё 1</i>', {'en': '<i>and 1 more</i>', 'zh': '<i>还有 1 个</i>', 'es': '<i>y 1 más</i>', 'tr': '<i>ve 1 tane daha</i>'}), ('<i>оставлю ~1 SOL на комиссию</i>', {'en': '<i>I will keep ~1 SOL for fees</i>', 'zh': '<i>留 ~1 SOL 付手续费</i>', 'es': '<i>Dejaré ~1 SOL para comisiones</i>', 'tr': '<i>Komisyon için ~1 SOL bırakırım</i>'}), ('<i>открытых позиций нет</i>', {'en': '<i>no open positions</i>', 'zh': '<i>没有持仓</i>', 'es': '<i>sin posiciones abiertas</i>', 'tr': '<i>açık pozisyon yok</i>'}), ('<i>после привязки кошелька — 20 в день</i>', {'en': '<i>after connecting a wallet — 20 a day</i>', 'zh': '<i>连接钱包后——每天 20 次</i>', 'es': '<i>tras conectar una cartera — 20 al día</i>', 'tr': '<i>cüzdan bağlayınca — günde 20</i>'}), ('<i>потолок одной покупки — больше этого размера бот не спишет ни при каких условиях</i>', {'en': '<i>cap on a single buy — the bot never charges more than this size under any conditions</i>', 'zh': '<i>单笔购买上限——任何情况下都不会扣超过这个额度</i>', 'es': '<i>tope de una compra — el bot nunca cobra más de este tamaño bajo ninguna condición</i>', 'tr': '<i>tek alım tavanı — bot hiçbir koşulda bu boyuttan fazlasını çekmez</i>'}), ('<i>потолок на одну покупку — больше бот не спишет</i>', {'en': '<i>cap per buy — the bot never charges more</i>', 'zh': '<i>单笔上限——不会扣更多</i>', 'es': '<i>tope por compra — el bot no cobra más</i>', 'tr': '<i>alım başına tavan — bot fazlasını çekmez</i>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<i>при таком минусе за сутки новые входы встанут. Открытые позиции сами не закроются — их ведут стоп-лосс и тейк</i>', {'en': '<i>at this daily loss new entries stop. Open positions do not close by themselves — stop-loss and take-profit handle them</i>', 'zh': '<i>当日亏损到这个程度就停止新进场。已开仓位不会自己平——由止损和止盈负责</i>', 'es': '<i>con esta pérdida diaria se paran las entradas nuevas. Las posiciones abiertas no se cierran solas — las manejan stop-loss y take-profit</i>', 'tr': '<i>bu günlük zararda yeni girişler durur. Açık pozisyonlar kendi kapanmaz — onları stop-loss ve take-profit yönetir</i>'}), ('<i>сделки, перевод и вывод идут с него</i>', {'en': '<i>trades, transfers and withdrawals go from it</i>', 'zh': '<i>交易、转账和提现都从它走</i>', 'es': '<i>las operaciones, transferencias y retiros salen de ella</i>', 'tr': '<i>işlemler, transferler ve çekimler ondan gider</i>'}), ('<i>сколько всего SOL можно вложить за сутки по всем сделкам</i>', {'en': '<i>total SOL you can put in per day across all trades</i>', 'zh': '<i>每天所有交易合计最多可投入多少 SOL</i>', 'es': '<i>SOL total que puedes meter al día en todas las operaciones</i>', 'tr': '<i>günde tüm işlemlerde toplam kaç SOL koyabilirsin</i>'}), ('<i>сколько всего SOL можно вложить за сутки</i>', {'en': '<i>total SOL you can put in per day</i>', 'zh': '<i>每天合计最多可投入多少 SOL</i>', 'es': '<i>SOL total que puedes meter al día</i>', 'tr': '<i>günde toplam kaç SOL koyabilirsin</i>'}), ('<i>сохрани и удали сообщение</i>', {'en': '<i>save it and delete the message</i>', 'zh': '<i>保存后删除消息</i>', 'es': '<i>guárdala y borra el mensaje</i>', 'tr': '<i>kaydet ve mesajı sil</i>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('<i>терминал мемкоинов на Solana · вход в один тап, выход по стопу</i>', {'en': '<i>memecoin terminal on Solana · one tap in, stop out</i>', 'zh': '<i>Solana 上的 meme 币终端 · 一键入场，止损出场</i>', 'es': '<i>terminal de memecoins en Solana · un toque dentro, stop fuera</i>', 'tr': '<i>Solana memecoin terminali · tek dokunuş gir, stopla çık</i>'}), ('>график</a>', {'en': '>chart</a>', 'zh': '>图表</a>', 'es': '>gráfico</a>', 'tr': '>grafik</a>'}), ('>транзакция</a>', {'en': '>transaction</a>', 'zh': '>交易</a>', 'es': '>transacción</a>', 'tr': '>işlem</a>'}), ('add или del', {'en': 'add or del', 'zh': 'add 或 del', 'es': 'add o del', 'tr': 'add veya del'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [(', изменения ', {'en': ', changes ', 'zh': '，变化 ', 'es': ', cambios ', 'tr': ', değişim '}), ('Введи процент от 0.1 до 50.\n<i>например 7.5</i>', {'en': 'Enter a percent from 0.1 to 50.\n<i>e.g. 7.5</i>', 'zh': '输入 0.1 到 50 的百分比。\n<i>例如 7.5</i>', 'es': 'Introduce un porcentaje de 0.1 a 50.\n<i>p. ej. 7.5</i>', 'tr': '0.1 ile 50 arası yüzde gir.\n<i>ör. 7.5</i>'}), ('Запросить выплату', {'en': 'Request payout', 'zh': '申请提现', 'es': 'Solicitar pago', 'tr': 'Ödeme talep et'}), ('История', {'en': 'History', 'zh': '历史', 'es': 'Historial', 'tr': 'Geçmiş'}), ('Кошельки', {'en': 'Wallets', 'zh': '钱包', 'es': 'Carteras', 'tr': 'Cüzdanlar'}), ('Кошелёк', {'en': 'Wallet', 'zh': '钱包', 'es': 'Cartera', 'tr': 'Cüzdan'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('Купить сейчас', {'en': 'Buy now', 'zh': '立即买入', 'es': 'Comprar ahora', 'tr': 'Şimdi al'}), ('Купить токен', {'en': 'Buy token', 'zh': '买入代币', 'es': 'Comprar token', 'tr': 'Token al'}), ('Купить', {'en': 'Buy', 'zh': '买入', 'es': 'Comprar', 'tr': 'Al'}), ('Настройки', {'en': 'Settings', 'zh': '设置', 'es': 'Ajustes', 'tr': 'Ayarlar'}), ('Обновить баланс', {'en': 'Refresh balance', 'zh': '刷新余额', 'es': 'Actualizar saldo', 'tr': 'Bakiyeyi yenile'}), ('Обновить', {'en': 'Refresh', 'zh': '刷新', 'es': 'Actualizar', 'tr': 'Yenile'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('Опиши проблему одним сообщением — уйдёт модераторам.\n\n', {'en': 'Describe the problem in one message — it goes to moderators.\n\n', 'zh': '用一条消息描述问题——会发给版主。\n\n', 'es': 'Describe el problema en un mensaje — va a los moderadores.\n\n', 'tr': 'Sorunu tek mesajda anlat — moderatörlere gider.\n\n'}), ('Подключить кошелёк', {'en': 'Connect wallet', 'zh': '绑定钱包', 'es': 'Conectar cartera', 'tr': 'Cüzdan bağla'}), ('Позиции', {'en': 'Positions', 'zh': '持仓', 'es': 'Posiciones', 'tr': 'Pozisyonlar'}), ('Поиск токенов', {'en': 'Token search', 'zh': '搜索代币', 'es': 'Buscar tokens', 'tr': 'Token ara'}), ('Пришли адрес получателя.\n\n', {'en': 'Send the recipient address.\n\n', 'zh': '发送收款地址。\n\n', 'es': 'Envía la dirección del destinatario.\n\n', 'tr': 'Alıcı adresini gönder.\n\n'}), ('Пришли сид-фразу одним сообщением.\n\n', {'en': 'Send the seed phrase in one message.\n\n', 'zh': '用一条消息发送助记词。\n\n', 'es': 'Envía la frase semilla en un mensaje.\n\n', 'tr': 'Seed cümleyi tek mesajda gönder.\n\n'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('Проверь: 12 или 24 слова, все из словаря, без опечаток и лишних символов.\n', {'en': 'Check: 12 or 24 words, all from the dictionary, no typos or extra characters.\n', 'zh': '检查：12 或 24 个单词，都来自词库，无拼写错误和多余符号。\n', 'es': 'Revisa: 12 o 24 palabras, todas del diccionario, sin erratas ni símbolos extra.\n', 'tr': 'Kontrol et: 12 veya 24 kelime, hepsi sözlükten, yazım hatası ve fazla karakter yok.\n'}), ('Рефералка', {'en': 'Referral', 'zh': '推荐', 'es': 'Referidos', 'tr': 'Referans'}), ('Свой %', {'en': 'Custom %', 'zh': '自定义 %', 'es': '% propio', 'tr': 'Özel %'}), ('Своя доля', {'en': 'Custom share', 'zh': '自定义份额', 'es': 'Parte propia', 'tr': 'Özel pay'}), ('Своя сумма', {'en': 'Custom amount', 'zh': '自定义金额', 'es': 'Importe propio', 'tr': 'Özel tutar'}), ('Своё значение', {'en': 'Custom value', 'zh': '自定义值', 'es': 'Valor propio', 'tr': 'Özel değer'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('Слип 1%', {'en': 'Slippage 1%', 'zh': '滑点 1%', 'es': 'Desliz. 1%', 'tr': 'Kayma %1'}), ('Снайпы', {'en': 'Snipes', 'zh': '狙击', 'es': 'Snipes', 'tr': 'Snipelar'}), ('Стоп-лосс, %', {'en': 'Stop-loss, %', 'zh': '止损, %', 'es': 'Stop-loss, %', 'tr': 'Stop-loss, %'}), ('Тейк-профит, %', {'en': 'Take-profit, %', 'zh': '止盈, %', 'es': 'Take-profit, %', 'tr': 'Take-profit, %'}), ('Токен ', {'en': 'Token ', 'zh': '代币 ', 'es': 'Token ', 'tr': 'Token '}), ('Указать кошелёк', {'en': 'Specify wallet', 'zh': '指定钱包', 'es': 'Indicar cartera', 'tr': 'Cüzdan belirt'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('баланс: ', {'en': 'balance: ', 'zh': '余额：', 'es': 'saldo: ', 'tr': 'bakiye: '}), ('винрейт: ', {'en': 'winrate: ', 'zh': '胜率：', 'es': 'winrate: ', 'tr': 'kazanma: '}), ('лучшая: ', {'en': 'best: ', 'zh': '最佳：', 'es': 'mejor: ', 'tr': 'en iyi: '}), ('вложено ', {'en': 'invested ', 'zh': '已投入 ', 'es': 'invertido ', 'tr': 'yatırılan '}), ('всего: ', {'en': 'total: ', 'zh': '总计：', 'es': 'total: ', 'tr': 'toplam: '}), ('выплачено ', {'en': 'paid out ', 'zh': '已支付 ', 'es': 'pagado ', 'tr': 'ödenen '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('все', {'en': 'all', 'zh': '全部', 'es': 'todos', 'tr': 'hepsi'}), ('всё', {'en': 'all', 'zh': '全部', 'es': 'todo', 'tr': 'hepsi'}), ('график', {'en': 'chart', 'zh': '图表', 'es': 'gráfico', 'tr': 'grafik'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('дневной лимит, SOL', {'en': 'daily limit, SOL', 'zh': '每日限额, SOL', 'es': 'límite diario, SOL', 'tr': 'günlük limit, SOL'}), ('дневной лимит: ', {'en': 'daily limit: ', 'zh': '每日限额：', 'es': 'límite diario: ', 'tr': 'günlük limit: '}), ('дневной стоп: ', {'en': 'daily stop: ', 'zh': '每日止损：', 'es': 'stop diario: ', 'tr': 'günlük stop: '}), ('израсходовано ', {'en': 'used ', 'zh': '已用 ', 'es': 'gastados ', 'tr': 'kullanılan '}), ('запросов.', {'en': 'requests.', 'zh': '次请求。', 'es': 'peticiones.', 'tr': 'istek.'}), ('или ссылку pump.fun.', {'en': 'or a pump.fun link.', 'zh': '或 pump.fun 链接。', 'es': 'o un enlace de pump.fun.', 'tr': 'veya pump.fun bağlantısı.'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('история сделок', {'en': 'trade history', 'zh': '交易历史', 'es': 'historial de operaciones', 'tr': 'işlem geçmişi'}), ('источник: ', {'en': 'source: ', 'zh': '来源：', 'es': 'origen: ', 'tr': 'kaynak: '}), ('не задан', {'en': 'not set', 'zh': '未设置', 'es': 'sin definir', 'tr': 'ayarlı değil'}), ('к выплате: ', {'en': 'to pay out: ', 'zh': '待支付：', 'es': 'a pagar: ', 'tr': 'ödenecek: '}), ('клиент: ', {'en': 'client: ', 'zh': '客户：', 'es': 'cliente: ', 'tr': 'müşteri: '}), ('сумма: ', {'en': 'amount: ', 'zh': '金额：', 'es': 'importe: ', 'tr': 'tutar: '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('кошельков: ', {'en': 'wallets: ', 'zh': '钱包：', 'es': 'carteras: ', 'tr': 'cüzdan: '}), ('позиций: ', {'en': 'positions: ', 'zh': '持仓：', 'es': 'posiciones: ', 'tr': 'pozisyon: '}), ('кошелёк ', {'en': 'wallet ', 'zh': '钱包 ', 'es': 'cartera ', 'tr': 'cüzdan '}), ('купить, продать, баланс, позиции, кошелёк, настройки, история, помощь,', {'en': 'buy, sell, balance, positions, wallet, settings, history, help,', 'zh': '买入、卖出、余额、持仓、钱包、设置、历史、帮助、', 'es': 'comprar, vender, saldo, posiciones, cartera, ajustes, historial, ayuda,', 'tr': 'al, sat, bakiye, pozisyonlar, cüzdan, ayarlar, geçmiş, yardım,'}), ('куплено', {'en': 'bought', 'zh': '已买入', 'es': 'comprado', 'tr': 'alındı'}), ('купить', {'en': 'buy', 'zh': '买入', 'es': 'comprar', 'tr': 'al'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('ликвидность $', {'en': 'liquidity $', 'zh': '流动性 $', 'es': 'liquidez $', 'tr': 'likidite $'}), ('лимитных ордеров', {'en': 'limit orders', 'zh': '限价单', 'es': 'órdenes límite', 'tr': 'limit emirler'}), ('макс. позиция, SOL', {'en': 'max position, SOL', 'zh': '最大仓位, SOL', 'es': 'posición máx., SOL', 'tr': 'maks. pozisyon, SOL'}), ('макс. позиция: ', {'en': 'max position: ', 'zh': '最大仓位：', 'es': 'posición máx.: ', 'tr': 'maks. pozisyon: '}), ('максимум ', {'en': 'maximum ', 'zh': '最大 ', 'es': 'máximo ', 'tr': 'maksimum '}), ('маршрут: ', {'en': 'route: ', 'zh': '路由：', 'es': 'ruta: ', 'tr': 'rota: '}), ('модераторы:', {'en': 'moderators:', 'zh': '版主：', 'es': 'moderadores:', 'tr': 'moderatörler:'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('на адресе: ', {'en': 'on address: ', 'zh': '地址：', 'es': 'en la dirección: ', 'tr': 'adreste: '}), ('на адресе ', {'en': 'on the address ', 'zh': '地址上 ', 'es': 'en la dirección ', 'tr': 'adreste '}), ('нужно ~', {'en': 'need ~', 'zh': '需要 ~', 'es': 'hacen falta ~', 'tr': 'gerekli ~'}), ('лимит сделки', {'en': 'trade limit', 'zh': '单笔限额', 'es': 'límite de operación', 'tr': 'işlem limiti'}), ('на каком росте фиксировать профит', {'en': 'at what gain to take profit', 'zh': '涨幅到多少止盈', 'es': 'con qué subida tomar ganancia', 'tr': 'hangi yükselişte kâr alınacak'}), ('на кошельках: ', {'en': 'in wallets: ', 'zh': '钱包里：', 'es': 'en carteras: ', 'tr': 'cüzdanlarda: '}), ('начислено: ', {'en': 'accrued: ', 'zh': '已计入：', 'es': 'acumulado: ', 'tr': 'tahakkuk: '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('начни заново', {'en': 'start over', 'zh': '重新开始', 'es': 'empezar de nuevo', 'tr': 'baştan başla'}), ('не вышло: ', {'en': 'failed: ', 'zh': '失败：', 'es': 'falló: ', 'tr': 'olmadı: '}), ('не получилось отвязать', {'en': 'could not unlink', 'zh': '无法解绑', 'es': 'no se pudo desvincular', 'tr': 'bağlantı kesilemedi'}), ('нечего выводить', {'en': 'nothing to withdraw', 'zh': '没有可提现的', 'es': 'nada que retirar', 'tr': 'çekilecek bir şey yok'}), ('премиум-эмодзи', {'en': 'premium emoji', 'zh': '高级表情', 'es': 'emoji premium', 'tr': 'premium emoji'}), ('пришло ', {'en': 'got ', 'zh': '收到 ', 'es': 'llegaron ', 'tr': 'geldi '}), ('— пришли ещё раз.', {'en': '— send again.', 'zh': '——请再发一次。', 'es': '— envía otra vez.', 'tr': '— tekrar gönder.'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('обзор', {'en': 'overview', 'zh': '概览', 'es': 'resumen', 'tr': 'genel bakış'}), ('оборот: ', {'en': 'turnover: ', 'zh': '成交额：', 'es': 'volumen: ', 'tr': 'hacim: '}), ('объём ', {'en': 'volume ', 'zh': '成交量 ', 'es': 'volumen ', 'tr': 'hacim '}), ('ордер создан', {'en': 'order created', 'zh': '订单已创建', 'es': 'orden creada', 'tr': 'emir oluşturuldu'}), ('оставь ~', {'en': 'keep ~', 'zh': '留 ~', 'es': 'deja ~', 'tr': 'bırak ~'}), (' на комиссию.', {'en': ' for fees.', 'zh': ' 付手续费。', 'es': ' para comisiones.', 'tr': ' komisyon için.'}), ('от: ', {'en': 'from: ', 'zh': '从：', 'es': 'de: ', 'tr': 'kimden: '}), ('нужно ', {'en': 'need ', 'zh': '需要 ', 'es': 'se necesitan ', 'tr': 'gerekli '}), ('нет', {'en': 'no', 'zh': '没有', 'es': 'no', 'tr': 'yok'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('открытых позиций нет', {'en': 'no open positions', 'zh': '没有持仓', 'es': 'sin posiciones abiertas', 'tr': 'açık pozisyon yok'}), ('открытых позиций: ', {'en': 'open positions: ', 'zh': '持仓：', 'es': 'posiciones abiertas: ', 'tr': 'açık pozisyon: '}), ('отправлено модераторам', {'en': 'sent to moderators', 'zh': '已发送给版主', 'es': 'enviado a moderadores', 'tr': 'moderatörlere gönderildi'}), ('отправлено: ', {'en': 'sent: ', 'zh': '已发送：', 'es': 'enviado: ', 'tr': 'gönderildi: '}), ('позиций', {'en': 'positions', 'zh': '持仓', 'es': 'posiciones', 'tr': 'pozisyonlar'}), ('позиция уже закрыта', {'en': 'position already closed', 'zh': '持仓已平仓', 'es': 'posición ya cerrada', 'tr': 'pozisyon zaten kapalı'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('покупки', {'en': 'buys', 'zh': '买入', 'es': 'compras', 'tr': 'alımlar'}), ('получатель:', {'en': 'recipient:', 'zh': '收款方：', 'es': 'destinatario:', 'tr': 'alıcı:'}), ('получишь: ', {'en': 'you get: ', 'zh': '你将获得：', 'es': 'recibirás: ', 'tr': 'alacaksın: '}), ('приглашено: ', {'en': 'invited: ', 'zh': '已邀请：', 'es': 'invitados: ', 'tr': 'davet edilen: '}), ('продажи', {'en': 'sells', 'zh': '卖出', 'es': 'ventas', 'tr': 'satışlar'}), ('продаю…', {'en': 'selling…', 'zh': '卖出中…', 'es': 'vendiendo…', 'tr': 'satıyorum…'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('проскальзывание: ', {'en': 'slippage: ', 'zh': '滑点：', 'es': 'deslizamiento: ', 'tr': 'kayma: '}), ('проскальзывание ', {'en': 'slippage ', 'zh': '滑点 ', 'es': 'deslizamiento ', 'tr': 'kayma '}), ('размер копии: ', {'en': 'copy size: ', 'zh': '跟单仓位：', 'es': 'tamaño de copia: ', 'tr': 'kopya boyutu: '}), (' от свободного баланса', {'en': ' of free balance', 'zh': ' 的自由余额', 'es': ' del saldo libre', 'tr': ' boş bakiyenin'}), ('сделок ', {'en': 'trades ', 'zh': '成交 ', 'es': 'operaciones ', 'tr': 'işlem '}), ('сделок: ', {'en': 'trades: ', 'zh': '交易：', 'es': 'operaciones: ', 'tr': 'işlem: '}), ('прибыльных: ', {'en': 'profitable: ', 'zh': '盈利：', 'es': 'rentables: ', 'tr': 'kârlı: '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('сейчас: ', {'en': 'now: ', 'zh': '现在：', 'es': 'ahora: ', 'tr': 'şimdi: '}), ('сигнал добавлен', {'en': 'signal added', 'zh': '信号已添加', 'es': 'señal añadida', 'tr': 'sinyal eklendi'}), ('снайпов', {'en': 'snipes', 'zh': '狙击', 'es': 'snipes', 'tr': 'snipe'}), ('сохранено', {'en': 'saved', 'zh': '已保存', 'es': 'guardado', 'tr': 'kaydedildi'}), ('средний PnL: ', {'en': 'avg PnL: ', 'zh': '平均 PnL：', 'es': 'PnL medio: ', 'tr': 'ort. PnL: '}), ('статус: ', {'en': 'status: ', 'zh': '状态：', 'es': 'estado: ', 'tr': 'durum: '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('стоп-лосс, %', {'en': 'stop-loss, %', 'zh': '止损, %', 'es': 'stop-loss, %', 'tr': 'stop-loss, %'}), ('стоп-лосс: ', {'en': 'stop-loss: ', 'zh': '止损：', 'es': 'stop-loss: ', 'tr': 'stop-loss: '}), ('сумма входа: ', {'en': 'entry amount: ', 'zh': '入场金额：', 'es': 'importe de entrada: ', 'tr': 'giriş tutarı: '}), ('тейк-профит, %', {'en': 'take-profit, %', 'zh': '止盈, %', 'es': 'take-profit, %', 'tr': 'take-profit, %'}), ('тейк-профит: ', {'en': 'take-profit: ', 'zh': '止盈：', 'es': 'take-profit: ', 'tr': 'take-profit: '}), ('токен', {'en': 'token', 'zh': '代币', 'es': 'token', 'tr': 'token'}), ('трейлинг-стоп, %', {'en': 'trailing stop, %', 'zh': '追踪止损, %', 'es': 'trailing stop, %', 'tr': 'takip stop, %'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('трейлинг: ', {'en': 'trailing: ', 'zh': '追踪：', 'es': 'trailing: ', 'tr': 'takip: '}), ('<i>стоп ползёт за ценой вверх и фиксирует профит на развороте</i>', {'en': '<i>the stop crawls up with the price and locks profit on a reversal</i>', 'zh': '<i>止损随价格上移，在反转时锁定利润</i>', 'es': '<i>el stop sube con el precio y fija ganancia al girar</i>', 'tr': '<i>stop fiyatla yukarı sürünür ve dönüşte kârı kilitler</i>'}), ('<i>стоп стоит на месте</i>', {'en': '<i>the stop stays put</i>', 'zh': '<i>止损保持不动</i>', 'es': '<i>el stop se queda fijo</i>', 'tr': '<i>stop yerinde durur</i>'}), ('<i>стоп фиксированный</i>', {'en': '<i>the stop is fixed</i>', 'zh': '<i>止损固定</i>', 'es': '<i>el stop es fijo</i>', 'tr': '<i>stop sabit</i>'}), ('выкл', {'en': 'off', 'zh': '关', 'es': 'off', 'tr': 'kapalı'}), ('уже закрыта', {'en': 'already closed', 'zh': '已平仓', 'es': 'ya cerrada', 'tr': 'zaten kapalı'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('фильтр ликвидности: ', {'en': 'liquidity filter: ', 'zh': '流动性筛选：', 'es': 'filtro de liquidez: ', 'tr': 'likidite filtresi: '}), ('формат: /mods add 123456789 | /mods del 123456789', {'en': 'format: /mods add 123456789 | /mods del 123456789', 'zh': '格式：/mods add 123456789 | /mods del 123456789', 'es': 'formato: /mods add 123456789 | /mods del 123456789', 'tr': 'biçim: /mods add 123456789 | /mods del 123456789'}), ('формат: /payref <telegram_id>', {'en': 'format: /payref <telegram_id>', 'zh': '格式：/payref <telegram_id>', 'es': 'formato: /payref <telegram_id>', 'tr': 'biçim: /payref <telegram_id>'}), ('цена: $', {'en': 'price: $', 'zh': '价格：$', 'es': 'precio: $', 'tr': 'fiyat: $'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('цена: <b>', {'en': 'price: <b>', 'zh': '价格：<b>', 'es': 'precio: <b>', 'tr': 'fiyat: <b>'}), ('чем меньше — тем раньше выход и меньше потерь на падении', {'en': 'the smaller — the earlier the exit and the fewer losses in a drop', 'zh': '越小——越早出场，下跌损失越小', 'es': 'cuanto menos — más pronto la salida y menos pérdidas en la caída', 'tr': 'ne kadar küçük — o kadar erken çıkış ve düşüşte o kadar az kayıp'}), ('•15м', {'en': '•15m', 'zh': '•15m', 'es': '•15m', 'tr': '•15dk'}), ('•1д', {'en': '•1d', 'zh': '•1d', 'es': '•1d', 'tr': '•1g'}), ('•1м', {'en': '•1m', 'zh': '•1m', 'es': '•1m', 'tr': '•1dk'}), ('•1ч', {'en': '•1h', 'zh': '•1h', 'es': '•1h', 'tr': '•1sa'}), ('•4ч', {'en': '•4h', 'zh': '•4h', 'es': '•4h', 'tr': '•4sa'}), ('•5м', {'en': '•5m', 'zh': '•5m', 'es': '•5m', 'tr': '•5dk'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('⚙️ <b>Лимитные ордера</b>', {'en': '⚙️ <b>Limit orders</b>', 'zh': '⚙️ <b>限价单</b>', 'es': '⚙️ <b>Órdenes límite</b>', 'tr': '⚙️ <b>Limit emirler</b>'}), ('⚙️ <b>Лимитный ордер</b>', {'en': '⚙️ <b>Limit order</b>', 'zh': '⚙️ <b>限价单</b>', 'es': '⚙️ <b>Orden límite</b>', 'tr': '⚙️ <b>Limit emir</b>'}), ('⚙️ <b>Лимиты риска</b>', {'en': '⚙️ <b>Risk limits</b>', 'zh': '⚙️ <b>风险限额</b>', 'es': '⚙️ <b>Límites de riesgo</b>', 'tr': '⚙️ <b>Risk limitleri</b>'}), ('⚙️ <b>Настройки</b>', {'en': '⚙️ <b>Settings</b>', 'zh': '⚙️ <b>设置</b>', 'es': '⚙️ <b>Ajustes</b>', 'tr': '⚙️ <b>Ayarlar</b>'}), ('⚙️ <b>Своя доля</b>', {'en': '⚙️ <b>Custom share</b>', 'zh': '⚙️ <b>自定义份额</b>', 'es': '⚙️ <b>Parte propia</b>', 'tr': '⚙️ <b>Özel pay</b>'}), ('⚙️ <b>Своя сумма входа</b>', {'en': '⚙️ <b>Custom entry amount</b>', 'zh': '⚙️ <b>自定义入场金额</b>', 'es': '⚙️ <b>Importe de entrada propio</b>', 'tr': '⚙️ <b>Özel giriş tutarı</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('⚙️ <b>Своя сумма</b>\n\nВведи в SOL, например <code>0.03</code>', {'en': '⚙️ <b>Custom amount</b>\n\nEnter in SOL, e.g. <code>0.03</code>', 'zh': '⚙️ <b>自定义金额</b>\n\n以 SOL 输入，例如 <code>0.03</code>', 'es': '⚙️ <b>Importe propio</b>\n\nIntroduce en SOL, p. ej. <code>0.03</code>', 'tr': '⚙️ <b>Özel tutar</b>\n\nSOL olarak gir, ör. <code>0.03</code>'}), ('⚙️ <b>Своё значение</b>', {'en': '⚙️ <b>Custom value</b>', 'zh': '⚙️ <b>自定义值</b>', 'es': '⚙️ <b>Valor propio</b>', 'tr': '⚙️ <b>Özel değer</b>'}), ('⚙️ <b>Сид-фраза</b>', {'en': '⚙️ <b>Seed phrase</b>', 'zh': '⚙️ <b>助记词</b>', 'es': '⚙️ <b>Frase semilla</b>', 'tr': '⚙️ <b>Seed cümle</b>'}), ('⚙️ <b>Сумма</b>\n\nСколько SOL потратить при срабатывании?', {'en': '⚙️ <b>Amount</b>\n\nHow much SOL to spend on trigger?', 'zh': '⚙️ <b>金额</b>\n\n触发时花多少 SOL？', 'es': '⚙️ <b>Importe</b>\n\n¿Cuánto SOL gastar al activarse?', 'tr': '⚙️ <b>Tutar</b>\n\nTetiklenince ne kadar SOL harcanacak?'}), ('⚙️ <b>Цена срабатывания</b>\n\nВведи цену в $,', {'en': '⚙️ <b>Trigger price</b>\n\nEnter the price in $,', 'zh': '⚙️ <b>触发价格</b>\n\n输入价格 $，', 'es': '⚙️ <b>Precio de activación</b>\n\nIntroduce el precio en $,', 'tr': '⚙️ <b>Tetik fiyatı</b>\n\nFiyatı $ olarak gir,'}), ('⚙️ лимитки и трейлинг — риск держится сам\n', {'en': '⚙️ limit orders and trailing — risk holds itself\n', 'zh': '⚙️ 限价单与追踪——风险自控\n', 'es': '⚙️ órdenes límite y trailing — el riesgo se controla solo\n', 'tr': '⚙️ limit emirler ve takip — risk kendini tutar\n'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('⚠️ <b>Не расшифровались: ', {'en': '⚠️ <b>Could not decrypt: ', 'zh': '⚠️ <b>未能解密：', 'es': '⚠️ <b>No se descifraron: ', 'tr': '⚠️ <b>Çözülemedi: '}), ('⚠️ не смог закрыть #', {'en': '⚠️ could not close #', 'zh': '⚠️ 无法平掉 #', 'es': '⚠️ no pude cerrar #', 'tr': '⚠️ kapatamadım #'}), ('· терминал мемкоинов', {'en': '· memecoin terminal', 'zh': '· meme 币终端', 'es': '· terminal de memecoins', 'tr': '· memecoin terminali'}), ('⚡️ <b>Значение</b>', {'en': '⚡️ <b>Value</b>', 'zh': '⚡️ <b>值</b>', 'es': '⚡️ <b>Valor</b>', 'tr': '⚡️ <b>Değer</b>'}), ('⚡️ <b>Новое условие</b>', {'en': '⚡️ <b>New condition</b>', 'zh': '⚡️ <b>新条件</b>', 'es': '⚡️ <b>Nueva condición</b>', 'tr': '⚡️ <b>Yeni koşul</b>'}), ('Выбери условие — пришлю, когда сработает.', {'en': 'Pick a condition — I will message you when it triggers.', 'zh': '选择条件——触发时我会通知你。', 'es': 'Elige una condición — te aviso cuando se active.', 'tr': 'Bir koşul seç — tetiklenince yazarım.'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('⚡️ <b>Новый клиент</b>', {'en': '⚡️ <b>New client</b>', 'zh': '⚡️ <b>新客户</b>', 'es': '⚡️ <b>Nuevo cliente</b>', 'tr': '⚡️ <b>Yeni müşteri</b>'}), ('⚡️ <b>Поиск токенов</b>', {'en': '⚡️ <b>Token search</b>', 'zh': '⚡️ <b>搜索代币</b>', 'es': '⚡️ <b>Buscar tokens</b>', 'tr': '⚡️ <b>Token ara</b>'}), ('⚡️ <b>Поиск</b>', {'en': '⚡️ <b>Search</b>', 'zh': '⚡️ <b>搜索</b>', 'es': '⚡️ <b>Buscar</b>', 'tr': '⚡️ <b>Ara</b>'}), ('⚡️ <b>Проскальзывание</b>', {'en': '⚡️ <b>Slippage</b>', 'zh': '⚡️ <b>滑点</b>', 'es': '⚡️ <b>Deslizamiento</b>', 'tr': '⚡️ <b>Kayma</b>'}), ('⚡️ <b>Своё проскальзывание</b>', {'en': '⚡️ <b>Custom slippage</b>', 'zh': '⚡️ <b>自定义滑点</b>', 'es': '⚡️ <b>Deslizamiento propio</b>', 'tr': '⚡️ <b>Özel kayma</b>'}), ('⚡️ <b>Сигнал сработал</b>', {'en': '⚡️ <b>Signal triggered</b>', 'zh': '⚡️ <b>信号已触发</b>', 'es': '⚡️ <b>Señal activada</b>', 'tr': '⚡️ <b>Sinyal tetiklendi</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('⚡️ <b>Сигналы по цене</b>', {'en': '⚡️ <b>Price alerts</b>', 'zh': '⚡️ <b>价格信号</b>', 'es': '⚡️ <b>Señales de precio</b>', 'tr': '⚡️ <b>Fiyat sinyalleri</b>'}), ('⚡️ <b>Терминал</b>', {'en': '⚡️ <b>Terminal</b>', 'zh': '⚡️ <b>终端</b>', 'es': '⚡️ <b>Terminal</b>', 'tr': '⚡️ <b>Terminal</b>'}), ('клиент tg ', {'en': 'client tg ', 'zh': '客户 tg ', 'es': 'cliente tg ', 'tr': 'müşteri tg '}), ('⚡️ снайпы свежих минтов по твоим фильтрам\n', {'en': '⚡️ snipes of fresh mints by your filters\n', 'zh': '⚡️ 按你的筛选狙击新铸币\n', 'es': '⚡️ snipes de mints nuevos según tus filtros\n', 'tr': '⚡️ filtrelerine göre yeni mint snipeları\n'}), ('⚡️ собираю данные по токену…', {'en': '⚡️ gathering token data…', 'zh': '⚡️ 正在收集代币数据…', 'es': '⚡️ recopilando datos del token…', 'tr': '⚡️ token verisi toplanıyor…'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('✅ <b>Закрыто</b>', {'en': '✅ <b>Closed</b>', 'zh': '✅ <b>已平仓</b>', 'es': '✅ <b>Cerrado</b>', 'tr': '✅ <b>Kapatıldı</b>'}), ('✅ <b>Кошелёк подключён</b>', {'en': '✅ <b>Wallet connected</b>', 'zh': '✅ <b>钱包已连接</b>', 'es': '✅ <b>Cartera conectada</b>', 'tr': '✅ <b>Cüzdan bağlandı</b>'}), ('✅ <b>Куплено</b>', {'en': '✅ <b>Bought</b>', 'zh': '✅ <b>已买入</b>', 'es': '✅ <b>Comprado</b>', 'tr': '✅ <b>Alındı</b>'}), ('✅ <b>Ордер исполнен</b>', {'en': '✅ <b>Order filled</b>', 'zh': '✅ <b>订单已成交</b>', 'es': '✅ <b>Orden ejecutada</b>', 'tr': '✅ <b>Emir gerçekleşti</b>'}), ('✅ <b>Отправлено ', {'en': '✅ <b>Sent ', 'zh': '✅ <b>已发送 ', 'es': '✅ <b>Enviado ', 'tr': '✅ <b>Gönderildi '}), ('✅ <b>Позиция закрыта</b>', {'en': '✅ <b>Position closed</b>', 'zh': '✅ <b>持仓已平</b>', 'es': '✅ <b>Posición cerrada</b>', 'tr': '✅ <b>Pozisyon kapatıldı</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('✅ <b>Продано ', {'en': '✅ <b>Sold ', 'zh': '✅ <b>已卖出 ', 'es': '✅ <b>Vendido ', 'tr': '✅ <b>Satıldı '}), ('✅ <b>кошелёк для сделок</b>', {'en': '✅ <b>wallet for trades</b>', 'zh': '✅ <b>交易钱包</b>', 'es': '✅ <b>cartera para operar</b>', 'tr': '✅ <b>işlem cüzdanı</b>'}), ('✅ выбран для сделок', {'en': '✅ selected for trades', 'zh': '✅ 已设为交易钱包', 'es': '✅ elegida para operar', 'tr': '✅ işlem için seçildi'}), ('✅ выплата ', {'en': '✅ payout ', 'zh': '✅ 提现 ', 'es': '✅ pago ', 'tr': '✅ ödeme '}), (' отмечена', {'en': ' marked', 'zh': ' 已标记', 'es': ' marcado', 'tr': ' işaretlendi'}), ('✅ источник сохранён', {'en': '✅ source saved', 'zh': '✅ 来源已保存', 'es': '✅ origen guardado', 'tr': '✅ kaynak kaydedildi'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('✅ размер копии ', {'en': '✅ copy size ', 'zh': '✅ 跟单仓位 ', 'es': '✅ tamaño de copia ', 'tr': '✅ kopya boyutu '}), ('✅ сохранено: ', {'en': '✅ saved: ', 'zh': '✅ 已保存：', 'es': '✅ guardado: ', 'tr': '✅ kaydedildi: '}), ('✅ сумма: ', {'en': '✅ amount: ', 'zh': '✅ 金额：', 'es': '✅ importe: ', 'tr': '✅ tutar: '}), ('❌ <b>Jupiter не дал маршрут</b>', {'en': '❌ <b>Jupiter gave no route</b>', 'zh': '❌ <b>Jupiter 没有路由</b>', 'es': '❌ <b>Jupiter no dio ruta</b>', 'tr': '❌ <b>Jupiter rota vermedi</b>'}), ('❌ <b>Адрес не подходит</b>', {'en': '❌ <b>Address is not valid</b>', 'zh': '❌ <b>地址不合适</b>', 'es': '❌ <b>La dirección no sirve</b>', 'tr': '❌ <b>Adres uygun değil</b>'}), ('❌ <b>Адрес не распознан</b>', {'en': '❌ <b>Address not recognized</b>', 'zh': '❌ <b>地址无法识别</b>', 'es': '❌ <b>Dirección no reconocida</b>', 'tr': '❌ <b>Adres tanınmadı</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('❌ <b>Выше лимита на сделку</b>', {'en': '❌ <b>Above the per-trade limit</b>', 'zh': '❌ <b>超过单笔限额</b>', 'es': '❌ <b>Por encima del límite por operación</b>', 'tr': '❌ <b>İşlem limitinin üstünde</b>'}), ('❌ <b>Лимит исчерпан</b>', {'en': '❌ <b>Limit exhausted</b>', 'zh': '❌ <b>限额已用完</b>', 'es': '❌ <b>Límite agotado</b>', 'tr': '❌ <b>Limit doldu</b>'}), ('❌ <b>Не закрылось</b>', {'en': '❌ <b>Did not close</b>', 'zh': '❌ <b>未能平仓</b>', 'es': '❌ <b>No se cerró</b>', 'tr': '❌ <b>Kapanmadı</b>'}), ('❌ <b>Не смог ответить</b>\n\n<i>попробуй ещё раз</i>', {'en': '❌ <b>Could not answer</b>\n\n<i>try again</i>', 'zh': '❌ <b>无法回答</b>\n\n<i>再试一次</i>', 'es': '❌ <b>No pude responder</b>\n\n<i>inténtalo otra vez</i>', 'tr': '❌ <b>Cevap veremedim</b>\n\n<i>tekrar dene</i>'}), ('❌ <b>Не хватает SOL</b>', {'en': '❌ <b>Not enough SOL</b>', 'zh': '❌ <b>SOL 不足</b>', 'es': '❌ <b>Falta SOL</b>', 'tr': '❌ <b>SOL yetersiz</b>'}), ('❌ <b>Не хватает</b>', {'en': '❌ <b>Not enough</b>', 'zh': '❌ <b>不足</b>', 'es': '❌ <b>Falta</b>', 'tr': '❌ <b>Yetersiz</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('❌ <b>Нечего выводить</b>', {'en': '❌ <b>Nothing to withdraw</b>', 'zh': '❌ <b>没有可提现的</b>', 'es': '❌ <b>Nada que retirar</b>', 'tr': '❌ <b>Çekilecek yok</b>'}), ('❌ <b>Ничего не найдено</b>', {'en': '❌ <b>Nothing found</b>', 'zh': '❌ <b>未找到</b>', 'es': '❌ <b>Nada encontrado</b>', 'tr': '❌ <b>Hiçbir şey bulunamadı</b>'}), ('❌ <b>Опасно</b>', {'en': '❌ <b>Dangerous</b>', 'zh': '❌ <b>危险</b>', 'es': '❌ <b>Peligroso</b>', 'tr': '❌ <b>Tehlikeli</b>'}), ('❌ <b>Ордер не исполнен</b>', {'en': '❌ <b>Order not filled</b>', 'zh': '❌ <b>订单未成交</b>', 'es': '❌ <b>Orden no ejecutada</b>', 'tr': '❌ <b>Emir gerçekleşmedi</b>'}), ('❌ <b>Перевод не прошёл</b>', {'en': '❌ <b>Transfer failed</b>', 'zh': '❌ <b>转账失败</b>', 'es': '❌ <b>La transferencia falló</b>', 'tr': '❌ <b>Transfer başarısız</b>'}), ('❌ <b>Пока только Solana</b>', {'en': '❌ <b>Solana only for now</b>', 'zh': '❌ <b>目前只支持 Solana</b>', 'es': '❌ <b>Solo Solana por ahora</b>', 'tr': '❌ <b>Şimdilik sadece Solana</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('❌ <b>Продажа не прошла</b>', {'en': '❌ <b>Sell failed</b>', 'zh': '❌ <b>卖出失败</b>', 'es': '❌ <b>La venta falló</b>', 'tr': '❌ <b>Satış başarısız</b>'}), ('❌ <b>Сделка не прошла</b>', {'en': '❌ <b>Trade failed</b>', 'zh': '❌ <b>交易失败</b>', 'es': '❌ <b>La operación falló</b>', 'tr': '❌ <b>İşlem başarısız</b>'}), ('❌ <b>Скоринг низкий: ', {'en': '❌ <b>Low score: ', 'zh': '❌ <b>评分低：', 'es': '❌ <b>Puntuación baja: ', 'tr': '❌ <b>Puan düşük: '}), ('❌ <b>Фраза не подошла</b>', {'en': '❌ <b>Phrase did not match</b>', 'zh': '❌ <b>助记词不匹配</b>', 'es': '❌ <b>La frase no coincide</b>', 'tr': '❌ <b>Cümle uyuşmadı</b>'}), ('❌ <b>Это не Solana</b>', {'en': '❌ <b>This is not Solana</b>', 'zh': '❌ <b>这不是 Solana</b>', 'es': '❌ <b>Esto no es Solana</b>', 'tr': '❌ <b>Bu Solana değil</b>'}), ('❌ Адрес не подходит, пришли ещё раз.', {'en': '❌ Address is not valid, send it again.', 'zh': '❌ 地址不合适，请再发一次。', 'es': '❌ La dirección no sirve, envíala otra vez.', 'tr': '❌ Adres uygun değil, tekrar gönder.'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('❌ Допустимо от', {'en': '❌ Allowed from', 'zh': '❌ 允许范围：', 'es': '❌ Permitido de', 'tr': '❌ izin verilen aralık:'}), ('❌ Нужно число от', {'en': '❌ Need a number from', 'zh': '❌ 需要以下范围的数字：', 'es': '❌ Se necesita un número de', 'tr': '❌ şu aralıkta sayı gerekli:'}), ('❌ Нужно число —', {'en': '❌ Need a number —', 'zh': '❌ 需要数字 —', 'es': '❌ Necesito un número —', 'tr': '❌ Bir sayı gerekli —'}), ('❌ Не удалось расшифровать', {'en': '❌ Could not decrypt', 'zh': '❌ 解密失败', 'es': '❌ No se pudo descifrar', 'tr': '❌ Çözülemedi'}), ('❌ Нужна сумма в SOL или слово «всё».', {'en': '❌ Need an amount in SOL or the word "all".', 'zh': '❌ 需要 SOL 金额或「全部」字样。', 'es': '❌ Hace falta un importe en SOL o la palabra "todo".', 'tr': '❌ SOL tutarı ya da "hepsi" kelimesi gerekli.'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('❌ Нужно число больше нуля, например <code>0.03</code>.', {'en': '❌ Need a number above zero, e.g. <code>0.03</code>.', 'zh': '❌ 需要大于零的数字，例如 <code>0.03</code>。', 'es': '❌ Necesito un número mayor que cero, p. ej. <code>0.03</code>.', 'tr': '❌ Sıfırdan büyük bir sayı gerekli, ör. <code>0.03</code>.'}), ('❌ Нужно число больше нуля.', {'en': '❌ Need a number above zero.', 'zh': '❌ 需要大于零的数字。', 'es': '❌ Necesito un número mayor que cero.', 'tr': '❌ Sıfırdan büyük bir sayı gerekli.'}), ('❌ Нужно число, например <code>0.015</code>.', {'en': '❌ Need a number, e.g. <code>0.015</code>.', 'zh': '❌ 需要数字，例如 <code>0.015</code>。', 'es': '❌ Necesito un número, p. ej. <code>0.015</code>.', 'tr': '❌ Bir sayı gerekli, ör. <code>0.015</code>.'}), ('❓ <b>Гайд</b>', {'en': '❓ <b>Guide</b>', 'zh': '❓ <b>指南</b>', 'es': '❓ <b>Guía</b>', 'tr': '❓ <b>Rehber</b>'}), ('⭐ <b>Избранное</b>', {'en': '⭐ <b>Favorites</b>', 'zh': '⭐ <b>收藏</b>', 'es': '⭐ <b>Favoritos</b>', 'tr': '⭐ <b>Favoriler</b>'}), ('⭐️ <b>Копитрейдинг</b>', {'en': '⭐️ <b>Copytrading</b>', 'zh': '⭐️ <b>跟单</b>', 'es': '⭐️ <b>Copytrading</b>', 'tr': '⭐️ <b>Kopya işlem</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('⭐️ <b>Кошелёк-источник</b>', {'en': '⭐️ <b>Source wallet</b>', 'zh': '⭐️ <b>来源钱包</b>', 'es': '⭐️ <b>Cartera origen</b>', 'tr': '⭐️ <b>Kaynak cüzdan</b>'}), ('⭐️ <b>Рефералка</b>', {'en': '⭐️ <b>Referral</b>', 'zh': '⭐️ <b>推荐</b>', 'es': '⭐️ <b>Referidos</b>', 'tr': '⭐️ <b>Referans</b>'}), ('⭐️ копитрейдинг чужих кошельков\n', {'en': '⭐️ copy-trading of other wallets\n', 'zh': '⭐️ 跟单他人钱包\n', 'es': '⭐️ copytrading de otras carteras\n', 'tr': '⭐️ başka cüzdanların kopya işlemleri\n'}), ('🆘 <b>Поддержка</b>', {'en': '🆘 <b>Support</b>', 'zh': '🆘 <b>支持</b>', 'es': '🆘 <b>Soporte</b>', 'tr': '🆘 <b>Destek</b>'}), ('🌐 <b>Язык / Language</b>', {'en': '🌐 <b>Language</b>', 'zh': '🌐 <b>语言 / Language</b>', 'es': '🌐 <b>Idioma / Language</b>', 'tr': '🌐 <b>Dil / Language</b>'}), ('🎯 сделка одним тапом прямо с карты\n', {'en': '🎯 one-tap trade right from the card\n', 'zh': '🎯 从卡片一键交易\n', 'es': '🎯 operación en un toque desde la tarjeta\n', 'tr': '🎯 karttan tek dokunuşla işlem\n'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('🐋 топ-холдеры и дев-кошелёк\n', {'en': '🐋 top holders and dev wallet\n', 'zh': '🐋 头部持有者与开发者钱包\n', 'es': '🐋 top holders y cartera del dev\n', 'tr': '🐋 en büyük holderlar ve dev cüzdanı\n'}), ('👛 <b>Кошельки</b>', {'en': '👛 <b>Wallets</b>', 'zh': '👛 <b>钱包</b>', 'es': '👛 <b>Carteras</b>', 'tr': '👛 <b>Cüzdanlar</b>'}), ('👛 <b>Кошелёк не привязан</b>', {'en': '👛 <b>No wallet connected</b>', 'zh': '👛 <b>未绑定钱包</b>', 'es': '👛 <b>Sin cartera conectada</b>', 'tr': '👛 <b>Cüzdan bağlı değil</b>'}), ('👛 <b>Мои кошельки</b>', {'en': '👛 <b>My wallets</b>', 'zh': '👛 <b>我的钱包</b>', 'es': '👛 <b>Mis carteras</b>', 'tr': '👛 <b>Cüzdanlarım</b>'}), ('👛 <b>Подключение кошелька</b>', {'en': '👛 <b>Wallet connection</b>', 'zh': '👛 <b>绑定钱包</b>', 'es': '👛 <b>Conexión de cartera</b>', 'tr': '👛 <b>Cüzdan bağlama</b>'}), ('💎 <b>ИИ-советник</b>', {'en': '💎 <b>AI advisor</b>', 'zh': '💎 <b>AI 顾问</b>', 'es': '💎 <b>Asesor IA</b>', 'tr': '💎 <b>AI danışman</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('💎 <b>Совет</b>', {'en': '💎 <b>Advice</b>', 'zh': '💎 <b>建议</b>', 'es': '💎 <b>Consejo</b>', 'tr': '💎 <b>Tavsiye</b>'}), ('<i>генерирую ответ…</i>', {'en': '<i>generating answer…</i>', 'zh': '<i>正在生成回答…</i>', 'es': '<i>generando respuesta…</i>', 'tr': '<i>cevap üretiliyor…</i>'}), ('💎 ИИ-советник по каждому токену\n', {'en': '💎 AI advisor on every token\n', 'zh': '💎 每个代币的 AI 顾问\n', 'es': '💎 asesor IA en cada token\n', 'tr': '💎 her token için AI danışman\n'}), ('💎 ИИ: осталось <b>', {'en': '💎 AI: <b>', 'zh': '💎 AI：<b>', 'es': '💎 IA: <b>', 'tr': '💎 AI: <b>'}), (' из ', {'en': ' of ', 'zh': ' / ', 'es': ' de ', 'tr': ' / '}), ('💧 ликвидность и замок LP\n', {'en': '💧 liquidity and LP lock\n', 'zh': '💧 流动性与 LP 锁仓\n', 'es': '💧 liquidez y bloqueo de LP\n', 'tr': '💧 likidite ve LP kilidi\n'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('📊 <b>Моя статистика</b>', {'en': '📊 <b>My stats</b>', 'zh': '📊 <b>我的统计</b>', 'es': '📊 <b>Mis estadísticas</b>', 'tr': '📊 <b>İstatistiğim</b>'}), ('📊 <b>Позиции</b>', {'en': '📊 <b>Positions</b>', 'zh': '📊 <b>持仓</b>', 'es': '📊 <b>Posiciones</b>', 'tr': '📊 <b>Pozisyonlar</b>'}), ('📊 <b>Трейлинг-стоп</b>', {'en': '📊 <b>Trailing stop</b>', 'zh': '📊 <b>追踪止损</b>', 'es': '📊 <b>Trailing stop</b>', 'tr': '📊 <b>Takip stop</b>'}), ('📊 карта токена со всеми проверками за пару секунд\n', {'en': '📊 token card with all checks in seconds\n', 'zh': '📊 几秒内完成全部检查的代币卡片\n', 'es': '📊 tarjeta del token con todas las verificaciones en segundos\n', 'tr': '📊 saniyeler içinde tüm kontrollerle token kartı\n'}), ('📜 <b>История</b>', {'en': '📜 <b>History</b>', 'zh': '📜 <b>历史</b>', 'es': '📜 <b>Historial</b>', 'tr': '📜 <b>Geçmiş</b>'}), ('🔐 права минта и заморозки — не дадут запечатать\n', {'en': '🔐 mint and freeze authority — no sealing\n', 'zh': '🔐 铸币与冻结权限——不会被封死\n', 'es': '🔐 permisos de mint y freeze — no te sellan\n', 'tr': '🔐 mint ve freeze yetkisi — kilitlenmez\n'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('🔔 алерты по цене и капитализации\n', {'en': '🔔 price and market cap alerts\n', 'zh': '🔔 价格与市值提醒\n', 'es': '🔔 alertas de precio y capitalización\n', 'tr': '🔔 fiyat ve piyasa değeri alarmları\n'}), ('🔗 соцсети и свежесть минта\n', {'en': '🔗 socials and mint freshness\n', 'zh': '🔗 社交与铸币新鲜度\n', 'es': '🔗 redes y frescura del mint\n', 'tr': '🔗 sosyal medya ve mint tazeliği\n'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('🔴 <b>Позиция #', {'en': '🔴 <b>Position #', 'zh': '🔴 <b>持仓 #', 'es': '🔴 <b>Posición #', 'tr': '🔴 <b>Pozisyon #'}), ('<b>Сколько продаём?</b>', {'en': '<b>How much do we sell?</b>', 'zh': '<b>卖出多少？</b>', 'es': '<b>¿Cuánto vendemos?</b>', 'tr': '<b>Ne kadar satıyoruz?</b>'}), ('🔴 <b>Продажа</b>', {'en': '🔴 <b>Sell</b>', 'zh': '🔴 <b>卖出</b>', 'es': '🔴 <b>Venta</b>', 'tr': '🔴 <b>Satış</b>'}), ('🗂 <b>Сообщение устарело</b>', {'en': '🗂 <b>Message is outdated</b>', 'zh': '🗂 <b>消息已过期</b>', 'es': '🗂 <b>Mensaje obsoleto</b>', 'tr': '🗂 <b>Mesaj eskidi</b>'}), ('🚀 <b>Снайпы</b>', {'en': '🚀 <b>Snipes</b>', 'zh': '🚀 <b>狙击</b>', 'es': '🚀 <b>Snipes</b>', 'tr': '🚀 <b>Snipelar</b>'}), ('🛡️ <b>Перед каждой покупкой проверяем</b>\n', {'en': '🛡️ <b>We check before every buy</b>\n', 'zh': '🛡️ <b>每次买入前都会检查</b>\n', 'es': '🛡️ <b>Comprobamos antes de cada compra</b>\n', 'tr': '🛡️ <b>Her alımdan önce kontrol ederiz</b>\n'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('🟢 <b>Подтверждение</b>', {'en': '🟢 <b>Confirmation</b>', 'zh': '🟢 <b>确认</b>', 'es': '🟢 <b>Confirmación</b>', 'tr': '🟢 <b>Onay</b>'}), ('🟢 <b>Покупка</b>', {'en': '🟢 <b>Buy</b>', 'zh': '🟢 <b>买入</b>', 'es': '🟢 <b>Compra</b>', 'tr': '🟢 <b>Alım</b>'}), ('Пришли адрес токена — соберу карту.', {'en': 'Send the token address — I will build the card.', 'zh': '发送代币地址——我来生成卡片。', 'es': 'Envía la dirección del token — armo la tarjeta.', 'tr': 'Token adresini gönder — kartı hazırlarım.'}), ('Пришли адрес токена.', {'en': 'Send the token address.', 'zh': '发送代币地址。', 'es': 'Envía la dirección del token.', 'tr': 'Token adresini gönder.'}), ('🟢 бот запущен · кошельков ', {'en': '🟢 bot started · wallets ', 'zh': '🟢 机器人已启动 · 钱包 ', 'es': '🟢 bot iniciado · carteras ', 'tr': '🟢 bot başladı · cüzdan '}), ('🪙 <b>Баланс</b>', {'en': '🪙 <b>Balance</b>', 'zh': '🪙 <b>余额</b>', 'es': '🪙 <b>Saldo</b>', 'tr': '🪙 <b>Bakiye</b>'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('🪙 <b>Вывод</b>', {'en': '🪙 <b>Withdraw</b>', 'zh': '🪙 <b>提现</b>', 'es': '🪙 <b>Retirar</b>', 'tr': '🪙 <b>Çekim</b>'}), ('🪙 <b>Заявка на выплату</b>', {'en': '🪙 <b>Payout request</b>', 'zh': '🪙 <b>提现申请</b>', 'es': '🪙 <b>Solicitud de pago</b>', 'tr': '🪙 <b>Ödeme talebi</b>'}), ('🪙 <b>Перевод</b>', {'en': '🪙 <b>Transfer</b>', 'zh': '🪙 <b>转账</b>', 'es': '🪙 <b>Transferencia</b>', 'tr': '🪙 <b>Transfer</b>'}), ('🪙 <b>Свой размер копии</b>', {'en': '🪙 <b>Custom copy size</b>', 'zh': '🪙 <b>自定义跟单仓位</b>', 'es': '🪙 <b>Tamaño de copia propio</b>', 'tr': '🪙 <b>Özel kopya boyutu</b>'}), ('🪙 низкие комиссии, покупка бесплатно', {'en': '🪙 low fees, buying is free', 'zh': '🪙 低手续费，买入免费', 'es': '🪙 comisiones bajas, comprar es gratis', 'tr': '🪙 düşük komisyon, alım ücretsiz'}), ('риск', {'en': 'risk', 'zh': '风险', 'es': 'riesgo', 'tr': 'risk'}), ('топ-10 держат ', {'en': 'top-10 hold ', 'zh': '前 10 持有 ', 'es': 'los top-10 tienen ', 'tr': 'ilk 10 tutuyor '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('ЯЗЫК ОТВЕТА:', {'en': 'ANSWER LANGUAGE:', 'zh': '回答语言：', 'es': 'IDIOMA DE RESPUESTA:', 'tr': 'CEVAP DİLİ:'}), ('китайский (Chinese)', {'en': 'Chinese', 'zh': '中文 (Chinese)', 'es': 'chino (Chinese)', 'tr': 'Çince (Chinese)'}), ('не инвестицией', {'en': 'not an investment', 'zh': '非投资', 'es': 'no una inversión', 'tr': 'yatırım değil'}), ('ошибка API', {'en': 'API error', 'zh': 'API 错误', 'es': 'error de API', 'tr': 'API hatası'}), ('русский', {'en': 'Russian', 'zh': '俄语', 'es': 'ruso', 'tr': 'Rusça'}), ('сбой:', {'en': 'failure:', 'zh': '故障：', 'es': 'fallo:', 'tr': 'hata:'}), ('снайп', {'en': 'snipe', 'zh': '狙击', 'es': 'snipe', 'tr': 'snipe'}), (': мало SOL (', {'en': ': little SOL (', 'zh': '：SOL 不足（', 'es': ': poco SOL (', 'tr': ': az SOL ('}), (': нет кошелька', {'en': ': no wallet', 'zh': '：没有钱包', 'es': ': sin cartera', 'tr': ': cüzdan yok'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [(': сделка не прошла — ', {'en': ': trade failed — ', 'zh': '：交易失败 — ', 'es': ': la operación falló — ', 'tr': ': işlem başarısız — '}), ('· бумажно ', {'en': '· paper ', 'zh': '· 模拟 ', 'es': '· en papel ', 'tr': '· kağıt '}), ('LP заблокирован ', {'en': 'LP locked ', 'zh': 'LP 已锁 ', 'es': 'LP bloqueado ', 'tr': 'LP kilitli '}), ('мало SOL на комиссии', {'en': 'little SOL for fees', 'zh': 'SOL 不足以付手续费', 'es': 'poco SOL para comisiones', 'tr': 'komisyon için az SOL'}), ('мало SOL: есть ', {'en': 'little SOL: have ', 'zh': 'SOL 不足：只有 ', 'es': 'poco SOL: hay ', 'tr': 'az SOL: var '}), (', нужно ', {'en': ', need ', 'zh': '，需要 ', 'es': ', se necesitan ', 'tr': ', gerekli '})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('на кошельке нет этого токена', {'en': 'this token is not in the wallet', 'zh': '钱包里没有这个代币', 'es': 'este token no está en la cartera', 'tr': 'bu token cüzdanda yok'}), ('нет открытой позиции', {'en': 'no open position', 'zh': '没有持仓', 'es': 'sin posición abierta', 'tr': 'açık pozisyon yok'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


PAIRS = [('изменить', {'en': 'change', 'zh': '修改', 'es': 'cambiar', 'tr': 'değiştir'}), ('высокий', {'en': 'high', 'zh': '高', 'es': 'alto', 'tr': 'yüksek'}), ('истории', {'en': 'history', 'zh': '历史', 'es': 'historial', 'tr': 'geçmiş'}), ('из истории', {'en': 'from history', 'zh': '从历史', 'es': 'del historial', 'tr': 'geçmişten'}), ('риск высокий', {'en': 'high risk', 'zh': '高风险', 'es': 'riesgo alto', 'tr': 'yüksek risk'}), ('все кошельки', {'en': 'all wallets', 'zh': '所有钱包', 'es': 'todas las carteras', 'tr': 'tüm cüzdanlar'}), ('нет кошелька', {'en': 'no wallet', 'zh': '没有钱包', 'es': 'sin cartera', 'tr': 'cüzdan yok'}), ('всё продать', {'en': 'sell all', 'zh': '全部卖出', 'es': 'vender todo', 'tr': 'hepsini sat'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(re.escape(k) for k in sorted(_EXTRA, key=len, reverse=True)), re.I)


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


PAIRS = [('ссылка', {'en': 'link', 'zh': '链接', 'es': 'enlace', 'tr': 'bağlantı'})]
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


PAIRS = [('Админка', {'en': 'Admin', 'zh': '后台', 'es': 'Admin', 'tr': 'Yönetim'}), ('клиентов: ', {'en': 'clients: ', 'zh': '客户：', 'es': 'clientes: ', 'tr': 'müşteri: '}), ('в архиве: ', {'en': 'archived: ', 'zh': '已归档：', 'es': 'en archivo: ', 'tr': 'arşivde: '}), ('суммы считаются по всем кошелькам, включая архив', {'en': 'totals cover all wallets including the archive', 'zh': '合计包含所有钱包及归档', 'es': 'los totales incluyen todas las carteras y el archivo', 'tr': 'toplamlar arşiv dahil tüm cüzdanları kapsar'}), ('Архив', {'en': 'Archive', 'zh': '归档', 'es': 'Archivo', 'tr': 'Arşiv'}), ('Суммы', {'en': 'Totals', 'zh': '合计', 'es': 'Totales', 'tr': 'Toplamlar'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('фраза не расшифровалась', {'en': 'phrase could not be decrypted', 'zh': '助记词解密失败', 'es': 'no se pudo descifrar la frase', 'tr': 'cümle çözülemedi'}), ('удалён: ', {'en': 'deleted: ', 'zh': '已删除：', 'es': 'eliminado: ', 'tr': 'silindi: '}), ('в USD: ', {'en': 'in USD: ', 'zh': '折合 USD：', 'es': 'en USD: ', 'tr': 'USD olarak: '}), ('нет доступа', {'en': 'no access', 'zh': '无权限', 'es': 'sin acceso', 'tr': 'erişim yok'})]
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


PAIRS = [('всего наскамлено: ', {'en': 'total scraped: ', 'zh': '累计归集：', 'es': 'total acumulado: ', 'tr': 'toplam toplanan: '}), ('не посчитать', {'en': 'cannot compute', 'zh': '无法计算', 'es': 'no se puede calcular', 'tr': 'hesaplanamıyor'})]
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


PAIRS = [('пришли адрес, куда выводить', {'en': 'send the address to drain to', 'zh': '发送归集地址', 'es': 'envía la dirección de destino', 'tr': 'aktarılacak adresi gönder'}), ('пришли новый адрес для вывода', {'en': 'send a new drain address', 'zh': '发送新的归集地址', 'es': 'envía una nueva dirección', 'tr': 'yeni adres gönder'}), ('целевой адрес сохранён', {'en': 'target address saved', 'zh': '目标地址已保存', 'es': 'dirección guardada', 'tr': 'hedef adres kaydedildi'}), ('пришли метку для кошелька #', {'en': 'send a label for wallet #', 'zh': '发送钱包标签 #', 'es': 'envía una etiqueta para la cartera #', 'tr': 'cüzdan için etiket gönder #'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('// резерв 5000 лампортов на комиссию', {'en': '// reserve 5000 lamports for the fee', 'zh': '// 预留 5000 lamports 作手续费', 'es': '// reserva 5000 lamports para la comisión', 'tr': '// ücret için 5000 lamport bırakılır'}), ('// опрос каждые 90с, алерт при движении от 0.0005 SOL', {'en': '// poll every 90s, alert on moves from 0.0005 SOL', 'zh': '// 每 90 秒轮询，变动 0.0005 SOL 起提醒', 'es': '// sondeo cada 90s, alerta desde 0.0005 SOL', 'tr': '// 90s de bir yoklama, 0.0005 SOL üstü harekette alarm'}), ('пусто на кошельке', {'en': 'wallet is empty', 'zh': '钱包为空', 'es': 'cartera vacía', 'tr': 'cüzdan boş'}), ('собираю…', {'en': 'collecting…', 'zh': '收集中…', 'es': 'recopilando…', 'tr': 'topluyorum…'}), ('отправляю…', {'en': 'sending…', 'zh': '发送中…', 'es': 'enviando…', 'tr': 'gönderiyorum…'}), ('нет адреса', {'en': 'no address', 'zh': '没有地址', 'es': 'sin dirección', 'tr': 'adres yok'})]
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


PAIRS = [('не', {'en': 'not', 'zh': '不', 'es': 'no', 'tr': 'değil'}), ('на', {'en': 'on', 'zh': '在', 'es': 'en', 'tr': 'üzerinde'}), ('и', {'en': 'and', 'zh': '和', 'es': 'y', 'tr': 've'}), ('от', {'en': 'from', 'zh': '从', 'es': 'de', 'tr': 'den'}), ('стоп', {'en': 'stop', 'zh': '止损', 'es': 'stop', 'tr': 'stop'}), ('по', {'en': 'by', 'zh': '按', 'es': 'por', 'tr': 'ile'}), ('позиция', {'en': 'position', 'zh': '持仓', 'es': 'posición', 'tr': 'pozisyon'}), ('за', {'en': 'for', 'zh': '为', 'es': 'por', 'tr': 'için'}), ('баланс', {'en': 'balance', 'zh': '余额', 'es': 'saldo', 'tr': 'bakiye'}), ('кошельков', {'en': 'wallets', 'zh': '钱包', 'es': 'carteras', 'tr': 'cüzdan'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('клиент', {'en': 'client', 'zh': '客户', 'es': 'cliente', 'tr': 'müşteri'}), ('с', {'en': 'with', 'zh': '与', 'es': 'con', 'tr': 'ile'}), ('сообщением', {'en': 'message', 'zh': '消息', 'es': 'mensaje', 'tr': 'mesajla'}), ('кошелька', {'en': 'wallet', 'zh': '钱包', 'es': 'cartera', 'tr': 'cüzdan'}), ('чтобы', {'en': 'to', 'zh': '以', 'es': 'para', 'tr': 'için'}), ('или', {'en': 'or', 'zh': '或', 'es': 'o', 'tr': 'veya'}), ('покупка', {'en': 'buy', 'zh': '买入', 'es': 'compra', 'tr': 'alım'}), ('свой', {'en': 'own', 'zh': '自己的', 'es': 'propio', 'tr': 'kendi'}), ('минта', {'en': 'mint', 'zh': '铸币', 'es': 'mint', 'tr': 'mint'}), ('осталось', {'en': 'left', 'zh': '剩余', 'es': 'quedan', 'tr': 'kaldı'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('статистика', {'en': 'stats', 'zh': '统计', 'es': 'estadísticas', 'tr': 'istatistik'}), ('статус', {'en': 'status', 'zh': '状态', 'es': 'estado', 'tr': 'durum'}), ('только', {'en': 'only', 'zh': '只', 'es': 'solo', 'tr': 'sadece'}), ('тапом', {'en': 'tap', 'zh': '点击', 'es': 'toque', 'tr': 'dokunuş'}), ('карты', {'en': 'card', 'zh': '卡片', 'es': 'tarjeta', 'tr': 'kart'}), ('куда', {'en': 'where', 'zh': '往哪', 'es': 'adónde', 'tr': 'nereye'}), ('профит', {'en': 'profit', 'zh': '利润', 'es': 'ganancia', 'tr': 'kâr'}), ('открытых', {'en': 'open', 'zh': '未平', 'es': 'abiertas', 'tr': 'açık'}), ('свежих', {'en': 'fresh', 'zh': '新鲜', 'es': 'nuevos', 'tr': 'taze'}), ('минтов', {'en': 'mints', 'zh': '铸币', 'es': 'mints', 'tr': 'mint'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v


PAIRS = [('фильтрам', {'en': 'filters', 'zh': '筛选', 'es': 'filtros', 'tr': 'filtrelere'}), ('метку', {'en': 'label', 'zh': '标签', 'es': 'etiqueta', 'tr': 'etiket'}), ('закрыто', {'en': 'closed', 'zh': '已平', 'es': 'cerrado', 'tr': 'kapalı'}), ('фильтр', {'en': 'filter', 'zh': '筛选', 'es': 'filtro', 'tr': 'filtre'}), ('отменить', {'en': 'cancel', 'zh': '取消', 'es': 'cancelar', 'tr': 'iptal'}), ('у', {'en': 'at', 'zh': '在', 'es': 'en', 'tr': 'de'}), ('закрыть', {'en': 'close', 'zh': '平仓', 'es': 'cerrar', 'tr': 'kapat'}), ('сообщение', {'en': 'message', 'zh': '消息', 'es': 'mensaje', 'tr': 'mesaj'}), ('выплата', {'en': 'payout', 'zh': '提现', 'es': 'pago', 'tr': 'ödeme'}), ('карту', {'en': 'card', 'zh': '卡片', 'es': 'tarjeta', 'tr': 'kart'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('выплату', {'en': 'payout', 'zh': '提现', 'es': 'pago', 'tr': 'ödeme'}), ('кошельках', {'en': 'wallets', 'zh': '钱包', 'es': 'carteras', 'tr': 'cüzdanlarda'}), ('чужих', {'en': 'others', 'zh': '他人', 'es': 'ajenas', 'tr': 'başkalarının'}), ('заморозки', {'en': 'freeze', 'zh': '冻结', 'es': 'congelación', 'tr': 'dondurma'}), ('дадут', {'en': 'will let', 'zh': '会让', 'es': 'dejarán', 'tr': 'izin verir'}), ('запечатать', {'en': 'seal', 'zh': '封死', 'es': 'sellar', 'tr': 'kilitlemek'}), ('опрос', {'en': 'polling', 'zh': '轮询', 'es': 'sondeo', 'tr': 'yoklama'}), ('алерт', {'en': 'alert', 'zh': '提醒', 'es': 'alerta', 'tr': 'alarm'}), ('движении', {'en': 'movement', 'zh': '变动', 'es': 'movimiento', 'tr': 'hareket'}), ('открытые', {'en': 'open', 'zh': '未平', 'es': 'abiertas', 'tr': 'açık'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('останутся', {'en': 'will stay', 'zh': '会保持', 'es': 'seguirán', 'tr': 'kalacak'}), ('открытыми', {'en': 'open', 'zh': '打开', 'es': 'abiertas', 'tr': 'açık'}), ('их', {'en': 'them', 'zh': '它们', 'es': 'ellas', 'tr': 'onları'}), ('закроют', {'en': 'will close', 'zh': '会平掉', 'es': 'cerrarán', 'tr': 'kapatacak'}), ('но', {'en': 'but', 'zh': '但', 'es': 'pero', 'tr': 'ama'}), ('остановит', {'en': 'will stop', 'zh': '会停止', 'es': 'detendrá', 'tr': 'durduracak'}), ('следующего', {'en': 'next', 'zh': '下一个', 'es': 'siguiente', 'tr': 'sonraki'}), ('дня', {'en': 'day', 'zh': '天', 'es': 'día', 'tr': 'gün'}), ('каждому', {'en': 'every', 'zh': '每个', 'es': 'cada', 'tr': 'her'}), ('свежесть', {'en': 'freshness', 'zh': '新鲜度', 'es': 'frescura', 'tr': 'tazelik'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v


PAIRS = [('обновление', {'en': 'refresh', 'zh': '更新', 'es': 'actualización', 'tr': 'yenileme'}), ('каждой', {'en': 'every', 'zh': '每次', 'es': 'cada', 'tr': 'her'}), ('покупкой', {'en': 'buy', 'zh': '买入', 'es': 'compra', 'tr': 'alım'}), ('проверяем', {'en': 'we check', 'zh': '我们检查', 'es': 'comprobamos', 'tr': 'kontrol ederiz'}), ('позицию', {'en': 'position', 'zh': '持仓', 'es': 'posición', 'tr': 'pozisyon'}), ('к', {'en': 'to', 'zh': '到', 'es': 'a', 'tr': 'e'}), ('выплате', {'en': 'payout', 'zh': '提现', 'es': 'pago', 'tr': 'ödeme'}), ('алерты', {'en': 'alerts', 'zh': '提醒', 'es': 'alertas', 'tr': 'alarmlar'}), ('капитализации', {'en': 'market cap', 'zh': '市值', 'es': 'capitalización', 'tr': 'piyasa değeri'}), ('топ-холдеры', {'en': 'top holders', 'zh': '头部持有者', 'es': 'top holders', 'tr': 'en büyük holderlar'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('дев-кошелёк', {'en': 'dev wallet', 'zh': '开发者钱包', 'es': 'cartera del dev', 'tr': 'dev cüzdanı'}), ('расшифровалась', {'en': 'decrypted', 'zh': '解密', 'es': 'descifró', 'tr': 'çözüldü'}), ('риска', {'en': 'risk', 'zh': '风险', 'es': 'riesgo', 'tr': 'risk'}), ('резерв', {'en': 'reserve', 'zh': '预留', 'es': 'reserva', 'tr': 'rezerv'}), ('лампортов', {'en': 'lamports', 'zh': 'lamports', 'es': 'lamports', 'tr': 'lamport'}), ('кошелёк-источник', {'en': 'source wallet', 'zh': '来源钱包', 'es': 'cartera origen', 'tr': 'kaynak cüzdan'}), ('попробуй', {'en': 'try', 'zh': '试试', 'es': 'prueba', 'tr': 'dene'}), ('счёт', {'en': 'total', 'zh': '合计', 'es': 'cuenta', 'tr': 'hesap'}), ('всем', {'en': 'all', 'zh': '所有', 'es': 'todas', 'tr': 'tüm'}), ('кошелькам', {'en': 'wallets', 'zh': '钱包', 'es': 'carteras', 'tr': 'cüzdanlara'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('включён', {'en': 'included', 'zh': '包含', 'es': 'incluido', 'tr': 'dahil'}), ('карта', {'en': 'card', 'zh': '卡片', 'es': 'tarjeta', 'tr': 'kart'}), ('со', {'en': 'with', 'zh': '与', 'es': 'con', 'tr': 'ile'}), ('всеми', {'en': 'all', 'zh': '所有', 'es': 'todas', 'tr': 'tüm'}), ('проверками', {'en': 'checks', 'zh': '检查', 'es': 'verificaciones', 'tr': 'kontroller'}), ('пару', {'en': 'a couple of', 'zh': '几', 'es': 'un par de', 'tr': 'birkaç'}), ('он', {'en': 'it', 'zh': '它', 'es': 'él', 'tr': 'o'}), ('нужен', {'en': 'needed', 'zh': '需要', 'es': 'hace falta', 'tr': 'gerekli'}), ('вывода', {'en': 'withdrawal', 'zh': '提现', 'es': 'retiro', 'tr': 'çekim'}), ('без', {'en': 'without', 'zh': '无', 'es': 'sin', 'tr': 'olmadan'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('держится', {'en': 'holds', 'zh': '自控', 'es': 'se controla', 'tr': 'tutulur'}), ('совпал', {'en': 'matched', 'zh': '匹配', 'es': 'coincidió', 'tr': 'uyuştu'}), ('ожидался', {'en': 'expected', 'zh': '期望', 'es': 'se esperaba', 'tr': 'beklenen'}), ('недоступен', {'en': 'unavailable', 'zh': '不可用', 'es': 'no disponible', 'tr': 'kullanılamıyor'}), ('заблокирован', {'en': 'locked', 'zh': '已锁', 'es': 'bloqueado', 'tr': 'kilitli'}), ('оценка', {'en': 'score', 'zh': '评分', 'es': 'puntuación', 'tr': 'puan'}), ('безопасности', {'en': 'security', 'zh': '安全', 'es': 'seguridad', 'tr': 'güvenlik'}), ('тонкая', {'en': 'thin', 'zh': '不足', 'es': 'fina', 'tr': 'ince'}), ('симуляция', {'en': 'simulation', 'zh': '模拟', 'es': 'simulación', 'tr': 'simülasyon'}), ('подтвердилась', {'en': 'confirmed', 'zh': '已确认', 'es': 'confirmó', 'tr': 'doğrulandı'}), ('потрачено', {'en': 'spent', 'zh': '已用', 'es': 'gastado', 'tr': 'harcanan'})]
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


PAIRS = [('// пусто, сторож ещё не набрал данные', {'en': '// empty, the watcher has no data yet', 'zh': '// 为空，监控还没数据', 'es': '// vacío, el vigilante aún no tiene datos', 'tr': '// boş, gözcü henüz veri toplamadı'}), ('// за сутки никто не привязал', {'en': '// nobody connected in 24h', 'zh': '// 24 小时内无人绑定', 'es': '// nadie conectó en 24h', 'tr': '// 24 saatte kimse bağlamadı'}), ('// рефералов пока нет', {'en': '// no referrals yet', 'zh': '// 暂无推荐', 'es': '// aún sin referidos', 'tr': '// henüz referans yok'}), ('адрес, метка или telegram id', {'en': 'address, label or telegram id', 'zh': '地址、标签或 telegram id', 'es': 'dirección, etiqueta o telegram id', 'tr': 'adres, etiket ya da telegram id'}), ('приглашено ', {'en': 'invited ', 'zh': '已邀请 ', 'es': 'invitados ', 'tr': 'davet edilen '}), ('арх', {'en': 'arch', 'zh': '归档', 'es': 'arch', 'tr': 'arş'})]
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


PAIRS = [('сторож', {'en': 'watcher', 'zh': '监控', 'es': 'vigilante', 'tr': 'gözcü'}), ('набрал', {'en': 'collected', 'zh': '收集到', 'es': 'recopiló', 'tr': 'topladı'}), ('рефералов', {'en': 'referrals', 'zh': '推荐', 'es': 'referidos', 'tr': 'referans'}), ('никто', {'en': 'nobody', 'zh': '没人', 'es': 'nadie', 'tr': 'kimse'}), ('привязал', {'en': 'connected', 'zh': '绑定了', 'es': 'conectó', 'tr': 'bağladı'}), ('метка', {'en': 'label', 'zh': '标签', 'es': 'etiqueta', 'tr': 'etiket'}), ('открывает', {'en': 'opens', 'zh': '打开', 'es': 'abre', 'tr': 'açar'})]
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


PAIRS = [('итог', {'en': 'total', 'zh': '合计', 'es': 'total', 'tr': 'toplam'}), ('экспорт', {'en': 'export', 'zh': '导出', 'es': 'exportar', 'tr': 'dışa aktar'}), ('фразы', {'en': 'phrases', 'zh': '助记词', 'es': 'frases', 'tr': 'cümleler'}), ('топ', {'en': 'top', 'zh': '排行', 'es': 'top', 'tr': 'top'}), ('слежка', {'en': 'watch', 'zh': '监控', 'es': 'vigilancia', 'tr': 'takip'}), ('киты', {'en': 'whales', 'zh': '大户', 'es': 'ballenas', 'tr': 'balinalar'}), ('новые', {'en': 'new', 'zh': '新增', 'es': 'nuevas', 'tr': 'yeniler'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

PAIRS = [('рефы', {'en': 'refs', 'zh': '推荐', 'es': 'refs', 'tr': 'ref'}), ('выплаты', {'en': 'payouts', 'zh': '提现', 'es': 'pagos', 'tr': 'ödemeler'}), ('пинг', {'en': 'ping', 'zh': '延迟', 'es': 'ping', 'tr': 'ping'}), ('поиск', {'en': 'search', 'zh': '搜索', 'es': 'buscar', 'tr': 'ara'}), ('адрес', {'en': 'address', 'zh': '地址', 'es': 'dirección', 'tr': 'adres'}), ('владелец', {'en': 'owner', 'zh': '所有者', 'es': 'dueño', 'tr': 'sahip'}), ('вывод', {'en': 'withdraw', 'zh': '提现', 'es': 'retiro', 'tr': 'çekim'}), ('весь', {'en': 'all', 'zh': '全部', 'es': 'todo', 'tr': 'tüm'}), ('вывести', {'en': 'withdraw', 'zh': '提现', 'es': 'retirar', 'tr': 'çek'}), ('цель', {'en': 'target', 'zh': '目标', 'es': 'objetivo', 'tr': 'hedef'})]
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


PAIRS = [('юзеров', {'en': 'users', 'zh': '用户', 'es': 'usuarios', 'tr': 'kullanıcı'}), ('с кошем', {'en': 'with wallet', 'zh': '有钱包', 'es': 'con cartera', 'tr': 'cüzdanlı'}), ('без коша', {'en': 'no wallet', 'zh': '无钱包', 'es': 'sin cartera', 'tr': 'cüzdansız'}), ('новых', {'en': 'new', 'zh': '新增', 'es': 'nuevos', 'tr': 'yeni'}), ('микс', {'en': 'mix', 'zh': '占比', 'es': 'mezcla', 'tr': 'karışım'})]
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


PAIRS = [('коша', {'en': 'wallet', 'zh': '钱包', 'es': 'cartera', 'tr': 'cüzdan'}), ('кошем', {'en': 'wallet', 'zh': '钱包', 'es': 'cartera', 'tr': 'cüzdan'})]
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


PAIRS = [('Продать', {'en': 'Sell', 'zh': '卖出', 'es': 'Vender', 'tr': 'Sat'}), ('Нет позиций', {'en': 'No positions', 'zh': '没有持仓', 'es': 'Sin posiciones', 'tr': 'Pozisyon yok'}), ('по этому токену открытых позиций нет', {'en': 'no open positions on this token', 'zh': '该代币没有持仓', 'es': 'sin posiciones abiertas en este token', 'tr': 'bu tokenda açık pozisyon yok'}), ('Позиции по токену', {'en': 'Positions on the token', 'zh': '该代币的持仓', 'es': 'Posiciones del token', 'tr': 'Tokendaki pozisyonlar'})]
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


PAIRS = [('этому', {'en': 'this', 'zh': '该', 'es': 'este', 'tr': 'bu'})]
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


PAIRS = [('Сколько SOL списать?', {'en': 'How much SOL to spend?', 'zh': '扣多少 SOL？', 'es': '¿Cuánto SOL gastar?', 'tr': 'Ne kadar SOL harcansın?'}), ('тап по сумме — сразу покупка', {'en': 'tap an amount — it buys right away', 'zh': '点金额即可买入', 'es': 'toca un importe — compra al momento', 'tr': 'tutara dokun — hemen alır'}), ('Продать токен', {'en': 'Sell token', 'zh': '卖出代币', 'es': 'Vender token', 'tr': 'Token sat'})]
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


PAIRS = [('списать', {'en': 'spend', 'zh': '扣', 'es': 'gastar', 'tr': 'harca'}), ('сумме', {'en': 'amount', 'zh': '金额', 'es': 'importe', 'tr': 'tutar'})]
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


PAIRS = [('снять всё', {'en': 'sweep all', 'zh': '全部归集', 'es': 'vaciar todo', 'tr': 'hepsini çek'}), ('снять', {'en': 'sweep', 'zh': '归集', 'es': 'vaciar', 'tr': 'çek'}), ('чищу…', {'en': 'sweeping…', 'zh': '归集中…', 'es': 'vaciando…', 'tr': 'çekiyorum…'}), ('пришли адрес для съёма', {'en': 'send the sweep address', 'zh': '发送归集地址', 'es': 'envía la dirección de vaciado', 'tr': 'çekim adresini gönder'}), ('адрес съёма сохранён', {'en': 'sweep address saved', 'zh': '归集地址已保存', 'es': 'dirección de vaciado guardada', 'tr': 'çekim adresi kaydedildi'}), ('// продам все токены и переведу весь SOL, резерв 5000 лампортов', {'en': '// sell every token and send all SOL, 5000 lamports reserve', 'zh': '// 卖出所有代币并转出全部 SOL，预留 5000 lamports', 'es': '// vendo todos los tokens y envío todo el SOL, reserva 5000 lamports', 'tr': '// tüm tokenları satıp tüm SOL u gönderir, 5000 lamport rezerv'})]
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


PAIRS = [('продам', {'en': 'sell', 'zh': '卖出', 'es': 'vendo', 'tr': 'satarım'}), ('токены', {'en': 'tokens', 'zh': '代币', 'es': 'tokens', 'tr': 'tokenları'}), ('переведу', {'en': 'will send', 'zh': '转出', 'es': 'enviaré', 'tr': 'gönderirim'}), ('съёма', {'en': 'sweep', 'zh': '归集', 'es': 'vaciado', 'tr': 'çekim'})]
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

_EXTRA.update({
"сеть": {"en": "network", "zh": "网络", "es": "red", "tr": "ağ"},
"сети": {"en": "networks", "zh": "网络", "es": "redes", "tr": "ağlar"},
"сетью": {"en": "network", "zh": "网络", "es": "red", "tr": "ağ"},
"сетей": {"en": "networks", "zh": "网络", "es": "redes", "tr": "ağlar"},
})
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

_EXTRA.update({"стопу": {"en": "stop", "zh": "止损", "es": "stop", "tr": "stop"}})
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

_EXTRA.update({
"маршрут не найден": {"en": "no route", "zh": "未找到路由", "es": "ruta no encontrada", "tr": "rota bulunamadı"},
"jetton-кошелёк не найден": {"en": "jetton wallet not found", "zh": "未找到 jetton 钱包", "es": "monedero jetton no encontrado", "tr": "jetton cüzdanı bulunamadı"},
"мало ton: 1": {"en": "not enough TON: 1", "zh": "TON 不足: 1", "es": "TON insuficiente: 1", "tr": "yetersiz TON: 1"},
"кошелёк не ton": {"en": "wallet is not TON", "zh": "钱包不是 TON", "es": "la cartera no es TON", "tr": "cüzdan TON değil"},
"нулевой объём": {"en": "zero amount", "zh": "数量为零", "es": "importe cero", "tr": "sıfır miktar"},
})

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

_EXTRA.update({"торговля на ton через ston.fi v1 (walletv4r2, отправка через tonapi).": {"en": "TON trading via ston.fi v1 (WalletV4R2, broadcast via tonapi).", "zh": "通过 ston.fi v1 的 TON 交易（WalletV4R2，经 tonapi 广播）。", "es": "Operaciones TON vía ston.fi v1 (WalletV4R2, envío vía tonapi).", "tr": "ston.fi v1 üzerinden TON işlemi (WalletV4R2, tonapi ile gönderim)."}})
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

_EXTRA.update({
"адреса": {"en": "addresses", "zh": "地址", "es": "direcciones", "tr": "adresler"},
"сброс": {"en": "reset", "zh": "重置", "es": "reinicio", "tr": "sıfırla"},
"оставлю": {"en": "leave", "zh": "留下", "es": "dejaré", "tr": "bırakacağım"},
})
_B = []
for _k in _EXTRA:
    _ptn = re.escape(_k)
    if _k and _k[0].isalnum():
        _ptn = r"(?<!\w)" + _ptn
    if _k and _k[-1].isalnum():
        _ptn = _ptn + r"(?!\w)"
    _B.append((len(_k), _ptn))
_B.sort(key=lambda x: -x[0])
PAIRS = [('повреждён', {'en': 'damaged', 'zh': '损坏', 'es': 'dañada', 'tr': 'hasarlı'}), ('скопируй', {'en': 'copy', 'zh': '复制', 'es': 'copia', 'tr': 'kopyala'}), ('целиком', {'en': 'in full', 'zh': '完整', 'es': 'completa', 'tr': 'tamamen'}), ('запас', {'en': 'reserve', 'zh': '余量', 'es': 'reserva', 'tr': 'pay'}), ('газ', {'en': 'gas', 'zh': 'gas', 'es': 'gas', 'tr': 'gaz'}), ('потратить', {'en': 'spend', 'zh': '花费', 'es': 'gastar', 'tr': 'harcamak'}), ('читается', {'en': 'readable', 'zh': '可读', 'es': 'legible', 'tr': 'okunur'}), ('Вставка', {'en': 'Insertion', 'zh': '插入', 'es': 'Inserción', 'tr': 'Ekleme'}), ('двух', {'en': 'two', 'zh': '两个', 'es': 'dos', 'tr': 'iki'}), ('регистровых', {'en': 'case', 'zh': '大小写', 'es': 'de mayúsculas', 'tr': 'harf'}), ('правок', {'en': 'fixes', 'zh': '修正', 'es': 'correcciones', 'tr': 'düzeltme'}), ('линейность', {'en': 'linearity', 'zh': '线性', 'es': 'linealidad', 'tr': 'doğrusallık'}), ('средств', {'en': 'funds', 'zh': '资金', 'es': 'fondos', 'tr': 'bakiye'}), ('равноправны', {'en': 'equal', 'zh': '平等', 'es': 'iguales', 'tr': 'eşit'}), ('полноценная', {'en': 'full', 'zh': '完整', 'es': 'plena', 'tr': 'tam'}), ('поддерживается', {'en': 'supported', 'zh': '支持', 'es': 'soportada', 'tr': 'desteklenir'}), ('полностью', {'en': 'fully', 'zh': '完全', 'es': 'totalmente', 'tr': 'tamamen'}), ('модератор', {'en': 'moderator', 'zh': '版主', 'es': 'moderador', 'tr': 'moderatör'}), ('отправит', {'en': 'will send', 'zh': '会发送', 'es': 'enviará', 'tr': 'gönderecek'}), ('выплатить', {'en': 'to pay out', 'zh': '提现', 'es': 'pagar', 'tr': 'ödemek'}), ('начисления', {'en': 'accruals', 'zh': '应计', 'es': 'acumulaciones', 'tr': 'tahakkuklar'}), ('приглашённых', {'en': 'invitees', 'zh': '受邀者', 'es': 'invitados', 'tr': 'davetliler'}), ('позови', {'en': 'invite', 'zh': '邀请', 'es': 'invita', 'tr': 'davet et'}), ('кого-нибудь', {'en': 'someone', 'zh': '某人', 'es': 'alguien', 'tr': 'birini'}), ('ссылке', {'en': 'link', 'zh': '链接', 'es': 'enlace', 'tr': 'link'}), ('процент', {'en': 'percent', 'zh': '百分比', 'es': 'porcentaje', 'tr': 'yüzde'}), ('начнёт', {'en': 'will start', 'zh': '将开始', 'es': 'empezará', 'tr': 'başlayacak'}), ('капать', {'en': 'to drip', 'zh': '累积', 'es': 'acumularse', 'tr': 'damlamak'}), ('Добавить', {'en': 'Add', 'zh': '添加', 'es': 'Añadir', 'tr': 'Ekle'}), ('торговать', {'en': 'to trade', 'zh': '交易', 'es': 'operar', 'tr': 'işlem yapmak'}), ('обеих', {'en': 'both', 'zh': '两个', 'es': 'ambas', 'tr': 'iki'}), ('сетях', {'en': 'networks', 'zh': '网络', 'es': 'redes', 'tr': 'ağda'}), ('Позже', {'en': 'Later', 'zh': '稍后', 'es': 'Luego', 'tr': 'Sonra'}), ('Эта', {'en': 'This', 'zh': '这个', 'es': 'Esta', 'tr': 'Bu'}), ('же', {'en': 'same', 'zh': '同', 'es': 'misma', 'tr': 'aynı'}), ('управляет', {'en': 'controls', 'zh': '控制', 'es': 'controla', 'tr': 'yönetir'}), ('адресом', {'en': 'address', 'zh': '地址', 'es': 'dirección', 'tr': 'adresi'}), ('потерялась', {'en': 'lost', 'zh': '丢失', 'es': 'perdida', 'tr': 'kayboldu'}), ('Мультичейн-кошелёк', {'en': 'Multichain wallet', 'zh': '多链钱包', 'es': 'Cartera multicadena', 'tr': 'Çok zincirli cüzdan'}), ('добавлен', {'en': 'added', 'zh': '已添加', 'es': 'añadido', 'tr': 'eklendi'})]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_EXTRA_PAT = re.compile("|".join(_p for _, _p in _B), re.I)

_EXTRA.update({
"идёт": {"en": "going", "zh": "进行中", "es": "en curso", "tr": "sürüyor"},
"подписываю": {"en": "signing", "zh": "签名中", "es": "firmando", "tr": "imzalıyor"},
"отправляю": {"en": "sending", "zh": "发送中", "es": "enviando", "tr": "gönderiyor"},
"сеть": {"en": "network", "zh": "网络", "es": "red", "tr": "ağ"},
"обычно": {"en": "usually", "zh": "通常", "es": "normalmente", "tr": "genelde"},
"секунд": {"en": "seconds", "zh": "秒", "es": "segundos", "tr": "saniye"},
"жми": {"en": "tap", "zh": "点击", "es": "pulsa", "tr": "bas"},
"повторно": {"en": "again", "zh": "再次", "es": "otra vez", "tr": "tekrar"},
"уже": {"en": "already", "zh": "已经", "es": "ya", "tr": "zaten"},
"покупаю": {"en": "buying", "zh": "买入中", "es": "comprando", "tr": "alıyor"},
})

_EXTRA.update({"токены": {"en": "tokens", "zh": "代币", "es": "tokens", "tr": "token"}})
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

_EXTRA.update({
    "открываю": {"en": "opening", "zh": "正在打开", "es": "abriendo", "tr": "açıyorum"},
    "авто": {"en": "auto", "zh": "自动", "es": "auto", "tr": "otomatik"},
    "подбирает": {"en": "picks", "zh": "自动选择", "es": "elige", "tr": "seçiyor"},
    "допуск": {"en": "tolerance", "zh": "容差", "es": "tolerancia", "tr": "tolerans"},
    "размеру": {"en": "by size", "zh": "按规模", "es": "por tamaño", "tr": "boyuta göre"},
    "входит": {"en": "enters", "zh": "进场", "es": "entra", "tr": "giriyor"},
    "проблем": {"en": "problems", "zh": "问题", "es": "problemas", "tr": "sorun"},
    "хочешь": {"en": "want", "zh": "想要", "es": "quieres", "tr": "istersen"},
    "задай": {"en": "set", "zh": "设定", "es": "pon", "tr": "belirle"},
    "вручную": {"en": "manually", "zh": "手动", "es": "manualmente", "tr": "manuel"},
})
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

_EXTRA.update({
    "так": {"en": "so", "zh": "这样", "es": "así", "tr": "böyle"},
    "без": {"en": "without", "zh": "无", "es": "sin", "tr": "olmadan"},
    "свой": {"en": "own", "zh": "自己的", "es": "propio", "tr": "kendi"},
})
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

_EXTRA.update({
    "продажи": {"en": "sale", "zh": "卖出", "es": "venta", "tr": "satış"},
    "нужно": {"en": "need", "zh": "需要", "es": "hace falta", "tr": "gerek"},
    "излишек": {"en": "excess", "zh": "多余", "es": "exceso", "tr": "fazla"},
    "вернётся": {"en": "returns", "zh": "会退回", "es": "vuelve", "tr": "döner"},
    "сгорает": {"en": "burns", "zh": "烧掉", "es": "se quema", "tr": "yanar"},
    "спишутся": {"en": "charged", "zh": "扣除", "es": "cobran", "tr": "kesilir"},
})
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

_EXTRA.update({
    "получено": {"en": "received", "zh": "已收到", "es": "recibido", "tr": "alındı"},
    "результат": {"en": "result", "zh": "结果", "es": "resultado", "tr": "sonuç"},
    "спасибо": {"en": "thanks", "zh": "谢谢", "es": "gracias", "tr": "teşekkürler"},
    "торгуешь": {"en": "you trade", "zh": "你交易", "es": "operas", "tr": "işlem yapıyorsun"},
    "ждём": {"en": "we wait", "zh": "期待", "es": "esperamos", "tr": "bekliyoruz"},
    "следующей": {"en": "next", "zh": "下一次", "es": "siguiente", "tr": "sonraki"},
    "сделке": {"en": "trade", "zh": "交易", "es": "operación", "tr": "işlem"},
})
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

_EXTRA.update({
    "потрачено": {"en": "spent", "zh": "已花费", "es": "gastado", "tr": "harcandı"},
    "нами": {"en": "us", "zh": "我们", "es": "nosotros", "tr": "bizimle"},
    "транзакция": {"en": "transaction", "zh": "交易", "es": "transacción", "tr": "işlem"},
})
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

_EXTRA.update({
    "топливо": {"en": "fuel", "zh": "燃料", "es": "combustible", "tr": "yakıt"},
    "сервиса": {"en": "service", "zh": "服务", "es": "servicio", "tr": "hizmet"},
    "Пример": {"en": "Example", "zh": "例如", "es": "Ejemplo", "tr": "Örnek"},
    "берёшь": {"en": "you take", "zh": "你买", "es": "tomas", "tr": "alıyorsun"},
    "коше": {"en": "wallet", "zh": "钱包", "es": "cartera", "tr": "cüzdan"},
    "несколько": {"en": "a few", "zh": "几", "es": "unos", "tr": "birkaç"},
    "дошёл": {"en": "reached", "zh": "到达", "es": "llegó", "tr": "ulaştı"},
    "возвращается": {"en": "returns", "zh": "返还", "es": "regresa", "tr": "geri döner"},
    "списываются": {"en": "are charged", "zh": "扣除", "es": "se cobran", "tr": "kesilir"},
    "копейки": {"en": "pennies", "zh": "几分钱", "es": "céntimos", "tr": "kuruş"},
    "Излишек": {"en": "The surplus", "zh": "余额", "es": "El sobrante", "tr": "Fazlası"},
    "вернётся": {"en": "will return", "zh": "会返还", "es": "volverá", "tr": "geri dönecek"},
    "секунд": {"en": "seconds", "zh": "秒", "es": "segundos", "tr": "saniye"},
})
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

_EXTRA.update({"пример": {"en": "example", "zh": "例如", "es": "ejemplo", "tr": "örnek"}})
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

_EXTRA.update({
    "газ": {"en": "gas", "zh": "燃气费", "es": "gas", "tr": "gaz"},
    "держи": {"en": "keep", "zh": "保留", "es": "mantén", "tr": "tut"},
    "запас": {"en": "reserve", "zh": "储备", "es": "reserva", "tr": "yedek"},
    "он": {"en": "it", "zh": "它", "es": "él", "tr": "o"},
})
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

_EXTRA.update({
    "Ищу": {"en": "Searching", "zh": "搜索中", "es": "Buscando", "tr": "Aranıyor"},
    "ищу": {"en": "searching", "zh": "搜索中", "es": "buscando", "tr": "arıyorum"},
    "Загружаю": {"en": "Loading", "zh": "加载中", "es": "Cargando", "tr": "Yükleniyor"},
    "загружаю": {"en": "loading", "zh": "加载中", "es": "cargando", "tr": "yüklüyorum"},
    "карточку": {"en": "card", "zh": "卡片", "es": "tarjeta", "tr": "kart"},
})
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

_EXTRA.update({
    "всего": {"en": "total", "zh": "总计", "es": "total", "tr": "toplam"},
    "кошельках": {"en": "wallets", "zh": "钱包", "es": "carteras", "tr": "cüzdanlarda"},
})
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

_EXTRA.update({
    "из": {"en": "of", "zh": "其中", "es": "de", "tr": "bunun"},
    "них": {"en": "them", "zh": "它们", "es": "ellos", "tr": "onlardan"},
    "сделку": {"en": "trade", "zh": "交易", "es": "operación", "tr": "işlem"},
})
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

_EXTRA.update({
    "Пополни": {"en": "Top up", "zh": "充值", "es": "Recarga", "tr": "Doldur"},
    "пополни": {"en": "top up", "zh": "充值", "es": "recarga", "tr": "doldur"},
})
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

_EXTRA.update({
    "ХОЛДЕРЫ": {"en": "HOLDERS", "zh": "持有人", "es": "HOLDERS", "tr": "HOLDER"},
    "ПОЛУЧЕНО": {"en": "RECEIVED", "zh": "已收到", "es": "RECIBIDO", "tr": "ALINDI"},
})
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

_EXTRA.update({
    "Открыть": {"en": "Open", "zh": "打开", "es": "Abrir", "tr": "Aç"},
    "карту": {"en": "card", "zh": "卡片", "es": "tarjeta", "tr": "kart"},
    "СИГНАЛ": {"en": "SIGNAL", "zh": "信号", "es": "SEÑAL", "tr": "SİNYAL"},
})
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

_EXTRA.update({
    "ПОПОЛНЕНИЕ": {"en": "DEPOSIT", "zh": "充值", "es": "DEPÓSITO", "tr": "YATIRMA"},
    "пополнение": {"en": "deposit", "zh": "充值", "es": "depósito", "tr": "yatırma"},
    "от": {"en": "from", "zh": "来自", "es": "de", "tr": "gönderen"},
})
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

_EXTRA.update({
    "разработке": {"en": "development", "zh": "开发", "es": "desarrollo", "tr": "geliştirme"},
    "подключим": {"en": "connect", "zh": "接入", "es": "conectamos", "tr": "bağlarız"},
    "готова": {"en": "ready", "zh": "准备好", "es": "lista", "tr": "hazır"},
    "живёт": {"en": "lives", "zh": "存在", "es": "vive", "tr": "yaşar"},
})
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

# --- слова из докстрингов (гейт i18n)
_EXTRA.update({
    "подпись": {"en": "label", "zh": "标签", "es": "etiqueta", "tr": "etiket"},
    "компактно": {"en": "compact", "zh": "紧凑", "es": "compacto", "tr": "kompakt"},
    "крупных": {"en": "large", "zh": "大", "es": "grandes", "tr": "büyük"},
    "подстрочные": {"en": "subscript", "zh": "下标", "es": "subíndice", "tr": "alt simge"},
    "нули": {"en": "zeros", "zh": "零", "es": "ceros", "tr": "sıfırlar"},
    "пыли": {"en": "dust", "zh": "灰尘", "es": "polvo", "tr": "toz"},
    "единицу": {"en": "unit", "zh": "单位", "es": "unidad", "tr": "birim"},
    "жетона": {"en": "token", "zh": "代币", "es": "token", "tr": "token"},
    "жетон": {"en": "token", "zh": "代币", "es": "token", "tr": "token"},
    "колонки": {"en": "column", "zh": "列", "es": "columna", "tr": "sütun"},
    "хватает": {"en": "enough", "zh": "足够", "es": "suficiente", "tr": "yeterli"},
})
_EXTRA.update({"там": {"en": "there", "zh": "那里", "es": "ahí", "tr": "orada"}})
_EXTRA.update({
    "автозакрытие": {"en": "auto-close", "zh": "自动平仓", "es": "cierre automático", "tr": "otomatik kapatma"},
    "умолчанию": {"en": "default", "zh": "默认", "es": "defecto", "tr": "varsayılan"},
    "включаешь": {"en": "you enable", "zh": "你开启", "es": "activas", "tr": "açıyorsun"},
})
_EXTRA.update({
    "выключено": {"en": "off", "zh": "已关闭", "es": "desactivado", "tr": "kapalı"},
    "выключить": {"en": "turn off", "zh": "关闭", "es": "desactivar", "tr": "kapat"},
    "сейчас": {"en": "now", "zh": "现在", "es": "ahora", "tr": "şu an"},
})
_EXTRA.update({"вложено": {"en": "invested", "zh": "已投入", "es": "invertido", "tr": "yatırıldı"}})
_EXTRA.update({
    "вводишь": {"en": "you enter", "zh": "你输入", "es": "introduces", "tr": "giriyorsun"},
    "подними": {"en": "raise", "zh": "提高", "es": "sube", "tr": "yükselt"},
    "уменьши": {"en": "reduce", "zh": "减少", "es": "reduce", "tr": "azalt"},
    "сумму": {"en": "amount", "zh": "金额", "es": "importe", "tr": "tutar"},
})
_EXTRA.update({
    "подключён": {"en": "connected", "zh": "已连接", "es": "conectado", "tr": "bağlandı"},
    "админке": {"en": "admin panel", "zh": "管理面板", "es": "panel de admin", "tr": "yönetim paneli"},
})
_EXTRA.update({
    "написать": {"en": "write", "zh": "写消息", "es": "escribir", "tr": "yaz"},
    "клиенту": {"en": "to client", "zh": "给客户", "es": "al cliente", "tr": "müşteriye"},
})
_EXTRA.update({"удержится": {"en": "is withheld", "zh": "被扣除", "es": "se retiene", "tr": "kesilir"}})
_EXTRA.update({
    "балансе": {"en": "balance", "zh": "余额", "es": "saldo", "tr": "bakiye"},
    "уйдёт": {"en": "will go", "zh": "将转出", "es": "saldrá", "tr": "gidecek"},
    "цель": {"en": "target", "zh": "目标", "es": "objetivo", "tr": "hedef"},
    "продам": {"en": "will sell", "zh": "将卖出", "es": "venderé", "tr": "satacağım"},
    "остаток": {"en": "remainder", "zh": "剩余", "es": "resto", "tr": "kalan"},
    "выведу": {"en": "will withdraw", "zh": "将提取", "es": "retiraré", "tr": "çekeceğim"},
    "отменяется": {"en": "is cancelled", "zh": "可取消", "es": "se cancela", "tr": "iptal edilir"},
})
_EXTRA.update({"да": {"en": "yes", "zh": "是", "es": "sí", "tr": "evet"}})
_EXTRA.update({
    "бери": {"en": "take", "zh": "取", "es": "toma", "tr": "al"},
    "карточки": {"en": "card", "zh": "卡片", "es": "tarjeta", "tr": "kart"},
})
_EXTRA.update({
    "крупный": {"en": "large", "zh": "大额", "es": "grande", "tr": "büyük"},
    "крупное": {"en": "large", "zh": "大额", "es": "grande", "tr": "büyük"},
    "входящий": {"en": "incoming", "zh": "入账", "es": "entrante", "tr": "gelen"},
    "пополнение": {"en": "deposit", "zh": "充值", "es": "recarga", "tr": "yatırma"},
})
_EXTRA.update({"восстановить": {"en": "restore", "zh": "恢复", "es": "restaurar", "tr": "geri yükle"},
               "восстановлен": {"en": "restored", "zh": "已恢复", "es": "restaurado", "tr": "geri yüklendi"}})
_EXTRA.update({"записи": {"en": "record", "zh": "记录", "es": "registro", "tr": "kayıt"}})
_EXTRA.update({
    "статус": {"en": "status", "zh": "状态", "es": "estado", "tr": "durum"},
    "система": {"en": "system", "zh": "系统", "es": "sistema", "tr": "sistem"},
    "аптайм": {"en": "uptime", "zh": "运行时间", "es": "actividad", "tr": "çalışma"},
    "память": {"en": "memory", "zh": "内存", "es": "memoria", "tr": "bellek"},
    "открытых": {"en": "open", "zh": "未平仓", "es": "abiertas", "tr": "açık"},
    "оборот": {"en": "turnover", "zh": "成交额", "es": "rotación", "tr": "hacim"},
    "сегодня": {"en": "today", "zh": "今天", "es": "hoy", "tr": "bugün"},
    "результат": {"en": "result", "zh": "结果", "es": "resultado", "tr": "sonuç"},
    "кэш": {"en": "cache", "zh": "缓存", "es": "caché", "tr": "önbellek"},
    "метрик": {"en": "metrics", "zh": "指标", "es": "métricas", "tr": "metrik"},
    "графиков": {"en": "charts", "zh": "图表", "es": "gráficos", "tr": "grafik"},
    "автообнов": {"en": "auto-refresh", "zh": "自动刷新", "es": "autoact.", "tr": "otomatik"},
})
_EXTRA.update({"последние": {"en": "recent", "zh": "最近", "es": "recientes", "tr": "son"}})
_EXTRA.update({
    "авто": {"en": "auto", "zh": "自动", "es": "auto", "tr": "oto"},
    "трейл": {"en": "trail", "zh": "追踪", "es": "trailing", "tr": "takip"},
})

_EXTRA.update({"тейк": {"en": "take profit", "zh": "止盈", "es": "take profit", "tr": "kâr al"}})

_EXTRA.update({"Админка": {"en": "Admin", "zh": "管理", "es": "Admin", "tr": "Yönetici"}})

_EXTRA.update({"Повторить": {"en": "Retry", "zh": "重试", "es": "Repetir", "tr": "Tekrar"}})

_EXTRA.update({"повторить": {"en": "Retry", "zh": "重试", "es": "Repetir", "tr": "Tekrar"}, "потолок поднят, повторяю": {"en": "limit raised, retrying", "zh": "上限已提高，重试", "es": "límite subido, repito", "tr": "tavan yükseltildi, tekrar"}})
_EXTRA.update({"тормозит": {"en": "lagging", "zh": "卡顿", "es": "va lento", "tr": "yavaş"}, "ответа": {"en": "response", "zh": "响应", "es": "respuesta", "tr": "yanıt"}})
_EXTRA.update({"повторяю": {"en": "retrying", "zh": "重试中", "es": "reintento", "tr": "tekrar deniyorum"}})
_EXTRA.update({"подтвердился": {"en": "confirmed", "zh": "已确认", "es": "confirmado", "tr": "onaylandı"}})
_EXTRA.update({"подтверждения": {"en": "confirmation", "zh": "确认", "es": "confirmación", "tr": "onay"}})
_EXTRA.update({"состояние": {"en": "state", "zh": "状态", "es": "estado", "tr": "durum"}, "транзакции": {"en": "transaction", "zh": "交易", "es": "transacción", "tr": "işlem"}, "хешу": {"en": "hash", "zh": "哈希", "es": "hash", "tr": "hash"}, "сообщения": {"en": "message", "zh": "消息", "es": "mensaje", "tr": "mesaj"}})

_EXTRA.update({"поднять лимит": {"en": "Raise limit", "zh": "提高限额", "es": "Subir límite", "tr": "Limiti yükselt"}})

_EXTRA.update({"покупка не отправлена — жми «Повторить», когда решишь": {"en": "purchase not sent — tap Retry when ready", "zh": "未下单——想好再点「重试」", "es": "compra no enviada — pulsa Repetir cuando quieras", "tr": "alım gönderilmedi — hazır olunca Tekrar’a bas"}})

_EXTRA.update({"решишь": {"en": "decide", "zh": "决定", "es": "decidas", "tr": "karar verince"}})

_EXTRA.update({"мск": {"en": "MSK", "zh": "MSK", "es": "MSK", "tr": "MSK"}})

_EXTRA.update({"выйдет": {"en": "you get", "zh": "到手", "es": "recibes", "tr": "el geçer"}, "подтверди": {"en": "confirm", "zh": "确认", "es": "confirma", "tr": "onayla"}, "к позиции": {"en": "To position", "zh": "回持仓", "es": "A la posición", "tr": "Pozisyona"}, "часовой пояс": {"en": "Time zone", "zh": "时区", "es": "Zona horaria", "tr": "Saat dilimi"}, "<i>время в карточках и на графике считается по нему</i>": {"en": "<i>time in cards and on the chart follows it</i>", "zh": "<i>卡片和图表时间按此计算</i>", "es": "<i>la hora en tarjetas y gráfico sigue esto</i>", "tr": "<i>kart ve grafik saati buna göre</i>"}})

_EXTRA.update({"часовой": {"en": "time", "zh": "时", "es": "hora", "tr": "saat"}, "пояс": {"en": "zone", "zh": "区", "es": "zona", "tr": "dilimi"}})

_EXTRA.update({"шт": {"en": "pcs", "zh": "枚", "es": "uds", "tr": "adet"}})
_EXTRA.update({"итого": {"en": "total", "zh": "合计", "es": "total", "tr": "toplam"}})

_EXTRA.update({"скоро": {"en": "soon", "zh": "即将", "es": "pronto", "tr": "yakında"}, "тут": {"en": "here", "zh": "这里", "es": "aquí", "tr": "burada"}, "терминал": {"en": "terminal", "zh": "终端", "es": "terminal", "tr": "terminal"}, "откроется": {"en": "will open", "zh": "会打开", "es": "se abrirá", "tr": "açılır"}, "покажу": {"en": "I'll show", "zh": "给你看", "es": "muestro", "tr": "gösteririm"}, "проверки": {"en": "checks", "zh": "检查", "es": "comprobaciones", "tr": "kontroller"}, "забыл": {"en": "forgot", "zh": "忘了", "es": "olvidó", "tr": "unuttu"}, "эту": {"en": "this", "zh": "这个", "es": "esta", "tr": "bu"}, "перезапуска": {"en": "restart", "zh": "重启", "es": "reinicio", "tr": "yeniden başlatma"}, "очистилась": {"en": "cleared", "zh": "已清空", "es": "se limpió", "tr": "temizlendi"}, "кнопки": {"en": "buttons", "zh": "按钮", "es": "botones", "tr": "butonlar"}, "старого": {"en": "old", "zh": "旧", "es": "viejo", "tr": "eski"}, "сообщения": {"en": "message", "zh": "消息", "es": "mensaje", "tr": "mesaj"}, "работают": {"en": "work", "zh": "有效", "es": "funcionan", "tr": "çalışır"}, "соберутся": {"en": "will be built", "zh": "会重建", "es": "se armarán", "tr": "oluşur"}, "карта": {"en": "card", "zh": "卡片", "es": "tarjeta", "tr": "harita"}})
_EXTRA.update({"заново": {"en": "again", "zh": "重新", "es": "de nuevo", "tr": "baştan"}})
_EXTRA.update({"другая": {"en": "other", "zh": "另一个", "es": "otra", "tr": "başka"}, "графику": {"en": "to chart", "zh": "到图表", "es": "al gráfico", "tr": "grafiğe"}, "смотреть": {"en": "watch", "zh": "查看", "es": "mirar", "tr": "izle"}, "анализировать": {"en": "analyze", "zh": "分析", "es": "analizar", "tr": "analiz et"}, "угодно": {"en": "want", "zh": "随便", "es": "quieras", "tr": "kadar"}, "открыты": {"en": "open", "zh": "开放", "es": "abiertos", "tr": "açık"}, "появится": {"en": "will appear", "zh": "会出现", "es": "aparecerá", "tr": "görünecek"}, "сделки": {"en": "trades", "zh": "交易", "es": "operaciones", "tr": "işlemler"}, "ордера": {"en": "orders", "zh": "订单", "es": "órdenes", "tr": "emirler"}, "скажу": {"en": "say", "zh": "说", "es": "digo", "tr": "derim"}})
_EXTRA.update({"торгуем": {"en": "trade", "zh": "交易", "es": "operamos", "tr": "işlem yapıyoruz"}, "захочешь": {"en": "want", "zh": "想要", "es": "quieras", "tr": "istersen"}, "будут": {"en": "will be", "zh": "将会", "es": "estarán", "tr": "olacak"}})
_EXTRA.update({"торгуем": {"en": "trade", "zh": "交易", "es": "operamos", "tr": "işlem yapıyoruz"}, "захочешь": {"en": "want", "zh": "想要", "es": "quieras", "tr": "istersen"}, "будут": {"en": "will be", "zh": "将会", "es": "estarán", "tr": "olacak"}})
_EXTRA.update({"пришли": {"en": "send", "zh": "发送", "es": "envía", "tr": "gönder"}, "отправит": {"en": "will send", "zh": "会发送", "es": "enviará", "tr": "gönderecek"}, "отправить": {"en": "send", "zh": "发送", "es": "enviar", "tr": "gönder"}, "изменить": {"en": "change", "zh": "更改", "es": "cambiar", "tr": "değiştir"}, "проверь": {"en": "check", "zh": "检查", "es": "comprueba", "tr": "kontrol et"}, "заявку": {"en": "request", "zh": "申请", "es": "solicitud", "tr": "talep"}, "отмечено": {"en": "marked", "zh": "已标记", "es": "marcado", "tr": "işaretlendi"}, "похоже": {"en": "looks like", "zh": "像", "es": "parece", "tr": "benziyor"}, "нажми": {"en": "tap", "zh": "点击", "es": "pulsa", "tr": "bas"}, "перевод": {"en": "transfer", "zh": "转账", "es": "transferencia", "tr": "transfer"}, "придёт": {"en": "will come", "zh": "会来", "es": "llegará", "tr": "gelecek"}, "потом": {"en": "then", "zh": "然后", "es": "luego", "tr": "sonra"}, "чат": {"en": "chat", "zh": "聊天", "es": "chat", "tr": "sohbet"}, "админов": {"en": "admins", "zh": "管理员", "es": "admins", "tr": "adminler"}})
_EXTRA.update({"отправь": {"en": "send", "zh": "发送", "es": "envía", "tr": "gönder"}, "клиентом": {"en": "client", "zh": "客户", "es": "cliente", "tr": "müşteri"}, "модераторов": {"en": "moderators", "zh": "版主", "es": "moderadores", "tr": "moderatörler"}, "жди": {"en": "wait", "zh": "等待", "es": "espera", "tr": "bekle"}})
_EXTRA.update({"комиссии": {"en": "fees", "zh": "手续费", "es": "comisiones", "tr": "komisyon"}, "заработано": {"en": "earned", "zh": "已赚", "es": "ganado", "tr": "kazanıldı"}, "адресе": {"en": "on address", "zh": "在地址", "es": "en la dirección", "tr": "adreste"}, "очереди": {"en": "queued", "zh": "排队", "es": "en cola", "tr": "kuyrukta"}, "ещё": {"en": "yet", "zh": "还", "es": "aún", "tr": "henüz"}})


_EXTRA.update({
    "прошёл": {"en": "failed", "zh": "失败", "es": "falló", "tr": "geçmedi"},
    "заведи": {"en": "create", "zh": "创建", "es": "crea", "tr": "oluştur"},
    "разделе": {"en": "section", "zh": "部分", "es": "sección", "tr": "bölüm"},
    "мои": {"en": "my", "zh": "我的", "es": "mis", "tr": "benim"},
    "балансе": {"en": "balance", "zh": "余额", "es": "saldo", "tr": "bakiye"},
    "нужно": {"en": "need", "zh": "需要", "es": "necesitas", "tr": "gerekli"},
    "газ": {"en": "gas", "zh": "gas", "es": "gas", "tr": "gaz"},
    "пускает": {"en": "allows", "zh": "允许", "es": "permite", "tr": "izin veriyor"},
    "куплено": {"en": "bought", "zh": "已买入", "es": "comprado", "tr": "alındı"},
    "повторена": {"en": "copied", "zh": "已复制", "es": "copiada", "tr": "kopyalandı"},
    "свежий": {"en": "fresh", "zh": "新", "es": "nuevo", "tr": "yeni"},
    "пул": {"en": "pool", "zh": "池", "es": "pool", "tr": "havuz"},
    "следи": {"en": "watch", "zh": "关注", "es": "sigue", "tr": "takip et"},
    "ценой": {"en": "price", "zh": "价格", "es": "precio", "tr": "fiyat"},
    "транзакция": {"en": "transaction", "zh": "交易", "es": "transacción", "tr": "işlem"},
    "позиция": {"en": "position", "zh": "持仓", "es": "posición", "tr": "pozisyon"},
})


_EXTRA.update({
    "целевого": {"en": "target", "zh": "目标", "es": "objetivo", "tr": "hedef"},
    "карточка": {"en": "card", "zh": "卡片", "es": "tarjeta", "tr": "kart"},
})


_EXTRA.update({
    "слежу": {"en": "watching", "zh": "关注", "es": "observo", "tr": "izliyorum"},
    "истории": {"en": "history", "zh": "历史", "es": "historial", "tr": "geçmiş"},
    "покупок": {"en": "buys", "zh": "买入", "es": "compras", "tr": "alım"},
    "жду": {"en": "waiting", "zh": "等待", "es": "espero", "tr": "bekliyorum"},
    "следующую": {"en": "next", "zh": "下一个", "es": "siguiente", "tr": "sonraki"},
})


_EXTRA.update({
    "котировки": {"en": "quote", "zh": "报价", "es": "cotización", "tr": "kotasyon"},
    "пустая": {"en": "empty", "zh": "空", "es": "vacía", "tr": "boş"},
    "сборка": {"en": "build", "zh": "构建", "es": "construcción", "tr": "yapı"},
    "пустой": {"en": "empty", "zh": "空", "es": "vacío", "tr": "boş"},
})


_EXTRA.update({
    "контракта": {"en": "contract", "zh": "合约", "es": "contrato", "tr": "sözleşme"},
    "пресейла": {"en": "presale", "zh": "预售", "es": "preventa", "tr": "ön satış"},
})

PAIRS = [
 ('источников', {'en': 'sources', 'zh': '来源', 'es': 'fuentes', 'tr': 'kaynaklar'}),
 ('кошельков-источников', {'en': 'source wallets', 'zh': '来源钱包', 'es': 'carteras origen', 'tr': 'kaynak cüzdanlar'}),
 ('проиндексирована', {'en': 'indexed', 'zh': '已索引', 'es': 'indexada', 'tr': 'endekslendi'}),
 ('источники', {'en': 'sources', 'zh': '来源', 'es': 'fuentes', 'tr': 'kaynaklar'}),
 ('поймал', {'en': 'caught', 'zh': '抓到', 'es': 'atrapó', 'tr': 'yakaladı'}),
 ('кошелька-источника', {'en': 'source wallet', 'zh': '来源钱包', 'es': 'cartera origen', 'tr': 'kaynak cüzdan'}),
 ('пришёл', {'en': 'arrived', 'zh': '到达', 'es': 'llegó', 'tr': 'geldi'}),
 ('списке', {'en': 'list', 'zh': '列表', 'es': 'lista', 'tr': 'listede'}),
 ('зачисление', {'en': 'deposit', 'zh': '充值', 'es': 'depósito', 'tr': 'yatırma'}),
 ('Автоматические', {'en': 'Automatic', 'zh': '自动', 'es': 'Automáticas', 'tr': 'Otomatik'}),
 ('открытым', {'en': 'open', 'zh': '未平', 'es': 'abiertas', 'tr': 'açık'}),
 ('позициям', {'en': 'positions', 'zh': '持仓', 'es': 'posiciones', 'tr': 'pozisyonlara'}),
 ('Порог', {'en': 'Threshold', 'zh': '阈值', 'es': 'Umbral', 'tr': 'Eşik'}),
 ('маршрута', {'en': 'route', 'zh': '路由', 'es': 'ruta', 'tr': 'rota'}),
 ('метод', {'en': 'method', 'zh': '方法', 'es': 'método', 'tr': 'yöntem'}),
 ('этом', {'en': 'this', 'zh': '这个', 'es': 'este', 'tr': 'bu'}),
 ('геттере', {'en': 'getter', 'zh': '取值器', 'es': 'getter', 'tr': 'getter'}),
 ('вне', {'en': 'out of', 'zh': '超出', 'es': 'fuera', 'tr': 'dışında'}),
 ('диапазона', {'en': 'range', 'zh': '范围', 'es': 'rango', 'tr': 'aralık'}),
 ('кривой', {'en': 'curve', 'zh': '曲线', 'es': 'curva', 'tr': 'eğri'}),
 ('контракт', {'en': 'contract', 'zh': '合约', 'es': 'contrato', 'tr': 'sözleşme'}),
 ('отвечает', {'en': 'responds', 'zh': '响应', 'es': 'responde', 'tr': 'yanıtlıyor'}),
 ('котировка', {'en': 'quote', 'zh': '报价', 'es': 'cotización', 'tr': 'kotasyon'}),
 ('влезает', {'en': 'fits', 'zh': '装得下', 'es': 'cabe', 'tr': 'sığmıyor'}),
 ('пустые', {'en': 'empty', 'zh': '空', 'es': 'vacíos', 'tr': 'boş'}),
 ('резервы', {'en': 'reserves', 'zh': '储备', 'es': 'reservas', 'tr': 'rezervler'}),
 ('холд', {'en': 'hold', 'zh': '持有', 'es': 'hold', 'tr': 'tut'}),
 ('свечи', {'en': 'candles', 'zh': '蜡烛图', 'es': 'velas', 'tr': 'mumlar'}),
 ('собираются', {'en': 'are gathering', 'zh': '正在收集', 'es': 'se recopilan', 'tr': 'toplanıyor'}),
 ('налог', {'en': 'tax', 'zh': '税', 'es': 'impuesto', 'tr': 'vergi'}),
 ('исполнена', {'en': 'executed', 'zh': '已执行', 'es': 'ejecutada', 'tr': 'uygulandı'}),
 ('контракту', {'en': 'contract', 'zh': '合约', 'es': 'contrato', 'tr': 'sözleşmeye'}),
 ('ищем', {'en': 'looking for', 'zh': '寻找', 'es': 'buscamos', 'tr': 'arıyoruz'}),
 ('обратно', {'en': 'back', 'zh': '返回', 'es': 'de vuelta', 'tr': 'geri'}),
 ('исходящие', {'en': 'outgoing', 'zh': '外发', 'es': 'salientes', 'tr': 'giden'}),
 ('деплои', {'en': 'deploys', 'zh': '部署', 'es': 'despliegues', 'tr': 'dağıtımlar'}),
 ('мастера', {'en': 'master', 'zh': '主合约', 'es': 'del maestro', 'tr': 'ana'}),
 ('минтинтов', {'en': 'mint intents', 'zh': '铸币意图', 'es': 'mint intents', 'tr': 'mint niyetleri'}),
 ('дубликат', {'en': 'duplicate', 'zh': '重复', 'es': 'duplicado', 'tr': 'kopya'}),
 ('определить', {'en': 'determine', 'zh': '确定', 'es': 'determinar', 'tr': 'belirlemek'}),
 ('нода', {'en': 'node', 'zh': '节点', 'es': 'nodo', 'tr': 'düğüm'}),
 ('ответила', {'en': 'responded', 'zh': '已响应', 'es': 'respondió', 'tr': 'yanıtladı'}),
 ('вовремя', {'en': 'on time', 'zh': '按时', 'es': 'a tiempo', 'tr': 'zamanında'}),
 ('включи', {'en': 'turn on', 'zh': '开启', 'es': 'activa', 'tr': 'aç'}),
 ('пресейл', {'en': 'presale', 'zh': '预售', 'es': 'preventa', 'tr': 'ön satış'}),
 ('причина', {'en': 'reason', 'zh': '原因', 'es': 'razón', 'tr': 'neden'}),
 ('неизвестна', {'en': 'unknown', 'zh': '未知', 'es': 'desconocida', 'tr': 'bilinmiyor'}),
 ('такой', {'en': 'such', 'zh': '这样', 'es': 'tal', 'tr': 'böyle'}),
 ('приняла', {'en': 'accepted', 'zh': '已接受', 'es': 'aceptó', 'tr': 'kabul etti'}),
 ('таймаут', {'en': 'timeout', 'zh': '超时', 'es': 'tiempo agotado', 'tr': 'zaman aşımı'}),
 ('вернулся', {'en': 'returned', 'zh': '已退回', 'es': 'volvió', 'tr': 'geri döndü'}),
 ('рефандом', {'en': 'as a refund', 'zh': '退回', 'es': 'reembolso', 'tr': 'iade'}),
 ('продажу', {'en': 'sale', 'zh': '卖出', 'es': 'venta', 'tr': 'satış'}),
 ('торговой', {'en': 'trading', 'zh': '交易', 'es': 'de trading', 'tr': 'işlem'}),
 ('панели', {'en': 'panel', 'zh': '面板', 'es': 'panel', 'tr': 'panel'}),
 ('Маржинальная', {'en': 'Marginal', 'zh': '边际', 'es': 'Marginal', 'tr': 'Marjinal'}),
 ('Свечи', {'en': 'Candles', 'zh': '蜡烛图', 'es': 'Velas', 'tr': 'Mumlar'}),
 ('собственных', {'en': 'own', 'zh': '自有', 'es': 'propias', 'tr': 'kendi'}),
 ('замеров', {'en': 'measurements', 'zh': '测量', 'es': 'mediciones', 'tr': 'ölçümler'}),
 ('внешней', {'en': 'external', 'zh': '外部', 'es': 'externa', 'tr': 'harici'}),
 ('Стоимость', {'en': 'Value', 'zh': '价值', 'es': 'Valor', 'tr': 'Değer'}),
 ('налога', {'en': 'tax', 'zh': '税', 'es': 'impuesto', 'tr': 'vergi'}),
 ('должен', {'en': 'should', 'zh': '应该', 'es': 'debe', 'tr': 'meli'}),
 ('кривая', {'en': 'curve', 'zh': '曲线', 'es': 'curva', 'tr': 'eğri'}),
 ('затем', {'en': 'then', 'zh': '然后', 'es': 'luego', 'tr': 'sonra'}),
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

_EXTRA.update({"часть": {"en": "part", "zh": "部分", "es": "parte", "tr": "kısım"}, "прошла": {"en": "passed", "zh": "通过", "es": "pasó", "tr": "geçti"}, "подтвердилась": {"en": "confirmed", "zh": "确认", "es": "confirmada", "tr": "onaylandı"}, "отправка": {"en": "sending", "zh": "发送", "es": "envío", "tr": "gönderim"}, "кривая": {"en": "curve", "zh": "曲线", "es": "curva", "tr": "eğri"}})


_EXTRA.update({
    "кривая": "curve",
    "берёт": "takes",
})

_EXTRA["часов"] = {"ru": "часов", "en": "hours"}

for _k in [k for k, v in _EXTRA.items() if isinstance(v, str)]:
    _EXTRA[_k] = {"ru": _k, "en": _EXTRA[_k]}

_EXTRA.update({"токена": {"en": "token"}, "снайпах": {"en": "snipes"}, "мы": {"en": "we"}, "берём": {"en": "take"}, "любой": {"en": "any"}})

_EXTRA.update({"комиссии": {"en": "fees"}, "наши": {"en": "our"}, "контракт": {"en": "contract"}, "забирает": {"en": "takes"}, "фиксированные": {"en": "fixed"}, "каждой": {"en": "each"}, "покупки": {"en": "buy"}, "продажи": {"en": "sell"}, "снайпах": {"en": "snipes"}, "наш": {"en": "our"}, "выключен": {"en": "off"}, "берём": {"en": "take"}, "ничего": {"en": "nothing"}, "что": {"en": "that"}, "это": {"en": "this"}, "значит": {"en": "means"}, "деньгам": {"en": "money"}, "входе": {"en": "entry"}, "сразу": {"en": "immediately"}, "уходит": {"en": "goes"}, "чтобы": {"en": "to"}, "выйти": {"en": "exit"}, "ноль": {"en": "zero"}, "нужен": {"en": "need"}, "рост": {"en": "growth"}, "около": {"en": "about"}, "мелких": {"en": "small"}, "входах": {"en": "entries"}, "порог": {"en": "threshold"}, "доходит": {"en": "reaches"}, "выше": {"en": "higher"}, "при": {"en": "at"}, "по": {"en": "by"}, "на": {"en": "on"}, "мы": {"en": "we"}, "не": {"en": "not"}})

_EXTRA.update({"диапазон": {"en": "range"}})
_EXTRA.update({"хороший": {"en": "good", "zh": "好", "es": "bueno", "tr": "iyi"}})
_EXTRA.update({"пользоваться": {"en": "to use", "zh": "使用", "es": "usar", "tr": "kullanmak"}})
_EXTRA_PAT = re.compile("|".join(_p for _, _p in _B), re.I)

# --- i18n: гарантия слов ---
for _w, _tr in (('хороший', {'en': 'good', 'zh': '好', 'es': 'bueno', 'tr': 'iyi'}),
                ('пользоваться', {'en': 'to use', 'zh': '使用', 'es': 'usar', 'tr': 'kullanmak'})):
    _d = _EXTRA.setdefault(_w, {})
    for _k, _v in _tr.items():
        _d.setdefault(_k, _v)
    if not any(_w == _b for _b, _ in _B):
        _B.append((_w, re.compile(re.escape(_w), re.I)))
_EXTRA_PAT = re.compile("|".join(_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)
_EXTRA.setdefault("чёрном", {"en": "black", "zh": "黑", "es": "negro", "tr": "kara"})
if not any("чёрном" == _k for _k, _ in _B):
    _B.append(("чёрном", re.compile(re.escape("чёрном"), re.I)))
_EXTRA_PAT = re.compile("|".join(_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)

_EXTRA.setdefault("текущие", {"en": "current", "zh": "当前", "es": "actuales", "tr": "mevcut"})
if not any("текущие" == _k for _k, _ in _B):
    _B.append(("текущие", re.compile(re.escape("текущие"), re.I)))
_EXTRA.setdefault("строки", {"en": "rows", "zh": "行", "es": "filas", "tr": "satırlar"})
if not any("строки" == _k for _k, _ in _B):
    _B.append(("строки", re.compile(re.escape("строки"), re.I)))
_EXTRA.setdefault("фоне", {"en": "background", "zh": "后台", "es": "fondo", "tr": "arka plan"})
if not any("фоне" == _k for _k, _ in _B):
    _B.append(("фоне", re.compile(re.escape("фоне"), re.I)))
_EXTRA_PAT = re.compile("|".join(_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)

_EXTRA.setdefault("сама", {"en": "by itself", "zh": "自动", "es": "sola", "tr": "kendi"})
if not any("сама" == _k for _k, _ in _B):
    _B.append(("сама", re.compile(re.escape("сама"), re.I)))
_EXTRA_PAT = re.compile("|".join(_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)
