import re
i = open("services/i18n.py", encoding="utf-8").read()

add = {
'"Кошельки":': '{"en": "Wallets", "zh": "钱包", "es": "Carteras", "tr": "Cüzdanlar"}',
'"кошельков":': '{"en": "wallets", "zh": "钱包", "es": "carteras", "tr": "cüzdan"}',
'"бот запущен":': '{"en": "bot started", "zh": "机器人已启动", "es": "bot iniciado", "tr": "bot başladı"}',
'"и ещё":': '{"en": "and", "zh": "还有", "es": "y", "tr": "ve"}',
'"Копитрейдинг копирует чужой кошелёк, Снайпы ловят свежие минты, Лимитки держат риск":':
 '{"en": "Copytrading mirrors a wallet, Snipes catch fresh mints, Limits cap the risk",'
 ' "zh": "跟单复制钱包，狙击捕捉新币，限额控制风险",'
 ' "es": "Copytrading copia una cartera, Snipes cazan mints, Límites controlan el riesgo",'
 ' "tr": "Kopya cüzdanı izler, Snipe yeni mint yakalar, Limit riski tutar"}',
}
for k, v in add.items():
    if k not in i:
        i = i.replace('"Аккаунт":', k + " " + v + ",\n" + '"Аккаунт":', 1)

new_loc = '''def localize(lang: str, text: str) -> str:
    if lang == "ru" or not lang:
        return text
    out = []
    for line in text.split("\\n"):
        plain = re.sub(r"<[^>]+>", "", line).strip()
        if plain in BY_RU:
            out.append(line.replace(plain, BY_RU[plain].get(lang, plain)))
            continue
        hit = next((k for k in BY_RU if plain.startswith(k + " ")), None)
        if hit:
            out.append(line.replace(hit, BY_RU[hit].get(lang, hit)))
            continue
        out.append(line)
    return "\\n".join(out)
'''
i = re.sub(r"def localize\(lang: str, text: str\) -> str:\n(?:    .*\n|\n)*?    return \"\\\\n\"\.join\(out\)\n",
           new_loc, i, count=1)
if not i.startswith("import re"):
    i = "import re\n\n" + i
open("services/i18n.py", "w", encoding="utf-8", newline="\n").write(i)

p = "tg.py"
s = open(p, encoding="utf-8").read()
s = s.replace('Btn("🌐 Язык", "m:lang", "help", "primary")', 'Btn("Язык", "m:lang", "help", "primary")', 1)
s = s.replace('"<i>Выбери язык бота. Меняется кнопкой 🌐 в меню.</i>"',
              '"<i>Выбери язык бота · Choose your language · 选择语言 · Elige idioma · Dil seç</i>"', 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
