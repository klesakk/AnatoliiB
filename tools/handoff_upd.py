#!/usr/bin/env python3
import pathlib, subprocess

P = pathlib.Path("HANDOFF.md")
s = P.read_text(encoding="utf-8")
a = "- `tools/dedupe.py` — докстринг с `PYTHONPATH=.`; `merge_open` — докстринг на английском."
b = a + "\n- Прогрев модели и шрифтов графика на старте (`_warm_chart`)."
assert a in s and b not in s
s = s.replace(a, b, 1)
s = s.replace("""## Не сделано
1. Прогрев моделей графиков на старте.
2. `trending()`""", """## Не сделано
1. `trending()`""")
s = s.replace("3. Solana-ветки карточки", "2. Solana-ветки карточки")
s = s.replace("4. Проверка «фабанка»", "3. Проверка «фабанка»")
P.write_text(s, encoding="utf-8")
print("HANDOFF обновлён")
