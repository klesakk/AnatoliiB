p = "services/i18n.py"
s = open(p, encoding="utf-8").read()

guide = """
GUIDE = {
"ru": "❓ <b>Гайд</b>\\n\\n<b>Подключение</b>\\nПрисылаешь сид-фразу — из неё выводится адрес, фраза шифруется и стирается из чата. Средства остаются на твоём адресе, бот лишь подписывает сделки.\\n\\n<b>Карта токена</b>\\nПеред покупкой показываю цену, капитализацию, ликвидность, объёмы, динамику, возраст, держателей и проверку прав. График — по кнопке.\\n\\n<b>Выход</b>\\n25 / 50 / 100% или своей долей — по рынку, либо автоматически: стоп-лосс и тейк-профит срабатывают без тебя, каждые 10 секунд.\\n\\n<b>Деньги</b>\\nВывод в один тап на любой адрес. Держи 0.005–0.01 SOL на комиссии и ренту.\\n\\n<b>Рефералка</b>\\nС каждого процента комиссии приглашённого тебе идёт часть. Начисленное копится, заявка на выплату — кнопкой в разделе.\\n\\n<b>Комиссия</b>\\n1% с продажи, при покупке 0.",
"en": "❓ <b>Guide</b>\\n\\n<b>Connect</b>\\nSend the seed phrase — the address is derived from it, the phrase is encrypted and deleted. Funds stay on your address, the bot only signs.\\n\\n<b>Token card</b>\\nBefore buying I show price, market cap, liquidity, volume, momentum, age, holders and authority checks. Chart by button.\\n\\n<b>Exit</b>\\n25 / 50 / 100% or a custom share at market, or automatically: stop-loss and take-profit fire without you every 10 seconds.\\n\\n<b>Money</b>\\nWithdraw in one tap to any address. Keep 0.005–0.01 SOL for fees and rent.\\n\\n<b>Referral</b>\\nYou get a share of every fee percent your invitee pays. It accrues, payout by button.\\n\\n<b>Fee</b>\\n1% on sells, 0 on buys.",
"zh": "❓ <b>指南</b>\\n\\n<b>连接</b>\\n发送助记词，由它生成地址，助记词加密并删除。资金留在你的地址，机器人只签名。\\n\\n<b>代币卡片</b>\\n买入前显示价格、市值、流动性、成交、走势、年龄、持有人与权限检查。图表用按钮。\\n\\n<b>退出</b>\\n市价 25 / 50 / 100% 或自定义比例，或自动：止损止盈每 10 秒触发。\\n\\n<b>资金</b>\\n一键提现到任意地址。留 0.005–0.01 SOL 付手续费。\\n\\n<b>推荐</b>\\n你从被邀请人的手续费中抽成，累计后可申请提现。\\n\\n<b>手续费</b>\\n卖出 1%，买入 0。",
"es": "❓ <b>Guía</b>\\n\\n<b>Conexión</b>\\nEnvía la frase semilla, de ella sale la dirección, se cifra y se borra. Los fondos quedan en tu dirección, el bot solo firma.\\n\\n<b>Ficha del token</b>\\nAntes de comprar muestro precio, capitalización, liquidez, volumen, impulso, edad, tenedores y checks. Gráfico por botón.\\n\\n<b>Salida</b>\\n25 / 50 / 100% o parte custom a mercado, o automático: stop y take saltan solos cada 10 segundos.\\n\\n<b>Dinero</b>\\nRetira en un toque a cualquier dirección. Deja 0.005–0.01 SOL para comisiones.\\n\\n<b>Referidos</b>\\nRecibes parte de cada comisión de tu invitado. Se acumula y se pide por botón.\\n\\n<b>Comisión</b>\\n1% al vender, 0 al comprar.",
"tr": "❓ <b>Rehber</b>\\n\\n<b>Bağlantı</b>\\nSeed cümleyi gönder, adres ondan üretilir, cümle şifrelenir ve silinir. Fonlar adresinde kalır, bot sadece imzalar.\\n\\n<b>Token kartı</b>\\nAlımdan önce fiyat, piyasa değeri, likidite, hacim, ivme, yaş, sahipler ve yetki kontrollerini gösteririm. Grafik butonla.\\n\\n<b>Çıkış</b>\\nPiyasadan %25 / 50 / 100 veya özel pay, ya da otomatik: stop ve take her 10 saniyede çalışır.\\n\\n<b>Para</b>\\nTek dokunuşla herhangi bir adrese çek. Komisyon için 0.005–0.01 SOL tut.\\n\\n<b>Referans</b>\\nDavetlinin komisyonundan pay alırsın. Birikir, butonla talep edilir.\\n\\n<b>Komisyon</b>\\nSatışta %1, alımda 0.",
}
"""
if "GUIDE = {" not in s:
    s = s + guide

extra = """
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
"""
if "Сначала подключи кошелёк" not in s:
    s = s + extra

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
