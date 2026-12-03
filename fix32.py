p = "services/i18n.py"
s = open(p, encoding="utf-8").read()
block = '''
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
"Сколько SOL? (или «всё»)": {"en": "How much SOL? (or \\u00aball\\u00bb)", "zh": "多少 SOL？（或“全部”）", "es": "¿Cuánto SOL? (o «todo»)", "tr": "Ne kadar SOL? (veya «hepsi»)"},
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
'''
if "Выбери кошелёк" not in s:
    s = s + block
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
