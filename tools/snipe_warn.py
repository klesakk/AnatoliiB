"""Add a risk warning to the snipe screen and translate its words.

Run: ./.venv/bin/python tools/snipe_warn.py
"""
import io

P = "tg.py"
I = "services/i18n.py"

BLOCK = (
    '            f"{DIV}\\n"\n'
    '            f"{em(\'warn\',\'⚠️\')} <b>РИСКОВАНО</b>\\n"\n'
    '            "<i>Депозит можно слить за минуты. Если нет конкретной цели — не используйте.</i>\\n"\n'
)

src = io.open(P, encoding="utf-8").read()
anchor = '    text = (f"{em(\'rocket\',\'🚀\')} <b>Снайпы</b>\\n{DIV}\\n"\n'
assert src.count(anchor) == 1, "якорь шапки: %d" % src.count(anchor)
assert src.count("Депозит можно слить") == 0, "блок уже вставлен"
src = src.replace(anchor, anchor + BLOCK)
io.open(P, "w", encoding="utf-8").write(src)

WORDS = {
    "рисковано": ("risky", "风险", "arriesgado", "riskli"),
    "депозит": ("deposit", "存款", "depósito", "depozito"),
    "слить": ("drain", " сливать", "drenar", "eritmek"),
    "минуты": ("minutes", "分钟", "minutos", "dakikalar"),
    "конкретной": ("specific", "具体", "concreta", "belirli"),
    "цели": ("goal", "目标", "objetivo", "hedef"),
    "не используйте": ("do not use", "不要使用", "no lo use", "kullanmayın"),
}

it = io.open(I, encoding="utf-8").read()
anchor2 = "_EXTRA = {\n"
assert it.count(anchor2) == 1, "якорь _EXTRA: %d" % it.count(anchor2)
add = ""
for ru, (en, zh, es, tr) in WORDS.items():
    if '"%s": {' % ru in it:
        continue
    add += '    "%s": {"en": "%s", "zh": "%s", "es": "%s", "tr": "%s"},\n' % (ru, en, zh, es, tr)
assert add, "все слова уже есть"
it = it.replace(anchor2, anchor2 + add)
io.open(I, "w", encoding="utf-8").write(it)
print("ok, добавлено слов:", add.count('": {'))
