import re
p = "services/i18n.py"
s = open(p, encoding="utf-8").read()

print("import re:", s.startswith("import re"))
print("ключ Кошельки:", '"Кошельки":' in s)
print("правило префикса:", 'startswith(k + " ")' in s)

if not s.startswith("import re"):
    s = "import re\n\n" + s

NEED = [
 ('"Кошельки":', '{"en": "Wallets", "zh": "钱包", "es": "Carteras", "tr": "Cüzdanlar"}'),
 ('"кошельков":', '{"en": "wallets", "zh": "钱包", "es": "carteras", "tr": "cüzdan"}'),
 ('"бот запущен":', '{"en": "bot started", "zh": "机器人已启动", "es": "bot iniciado", "tr": "bot başladı"}'),
 ('"и ещё":', '{"en": "and", "zh": "还有", "es": "y", "tr": "ve"}'),
 ('"Копитрейдинг копирует чужой кошелёк, Снайпы ловят свежие миты, Лимитки держат риск":',
  '{"en": "Copytrading mirrors a wallet, Snipes catch mints, Limits cap risk",'
  ' "zh": "跟单复制钱包，狙击捕捉新币，限额控制风险",'
  ' "es": "Copytrading copia cartera, Snipes cazan mints, Límites limitan riesgo",'
  ' "tr": "Kopya cüzdanı izler, Snipe mint yakalar, Limit riski tutar"}'),
]
for k, v in NEED:
    if k not in s:
        s = s.replace('"Аккаунт":', k + " " + v + ",\n" + '"Аккаунт":', 1)

i = s.find("def localize(")
j = s.find("def word(")
if i > 0 and j > i:
    s = s[:i] + '''def localize(lang: str, text: str) -> str:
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


''' + s[j:]

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("записано")
