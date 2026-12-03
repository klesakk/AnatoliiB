import os
os.makedirs("services", exist_ok=True)
i18n = r'''LANGS = [("ru", "🇷🇺 Русский"), ("en", "🇬🇧 English"), ("zh", "🇨🇳 中文"),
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
"Аккаунт": {"en": "Account", "zh": "账户", "es": "Cuenta", "tr": "Hesap"},
"Сохранено": {"en": "Saved", "zh": "已保存", "es": "Guardado", "tr": "Kaydedildi"},
"Максимальная позиция": {"en": "Max position", "zh": "最大仓位", "es": "Posición máxima", "tr": "Maks pozisyon"},
"Дневной лимит": {"en": "Daily limit", "zh": "每日限额", "es": "Límite diario", "tr": "Günlük limit"},
}

def localize(lang: str, text: str) -> str:
    if lang == "ru" or not lang:
        return text
    out = []
    for line in text.split("\n"):
        s = line.strip()
        if s in BY_RU:
            out.append(line.replace(s, BY_RU[s].get(lang, s)))
            continue
        if ": " in s:
            pre = s.split(": ", 1)[0]
            if pre in BY_RU:
                out.append(line.replace(pre + ": ", BY_RU[pre].get(lang, pre) + ": "))
                continue
        out.append(line)
    return "\n".join(out)

def word(lang: str, ru: str) -> str:
    return BY_RU.get(ru, {}).get(lang, ru)
'''
open("services/i18n.py", "w", encoding="utf-8", newline="\n").write(i18n)
print("i18n.py создан")
