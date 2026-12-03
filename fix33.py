p = "services/i18n.py"
s = open(p, encoding="utf-8").read()
block = '''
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
'''
if '"ликв."' not in s:
    s = s + block

old = '    return "\\n".join(out)'
if old in s:
    s = s.replace(old, '    text = re.sub(r"\\?{2,}", "?", "\\n".join(out))\n    return re.sub(r"!{2,}", "!", text)', 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
