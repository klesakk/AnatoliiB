"""Print i18n structure and existing dedust/gas words."""
from pathlib import Path

p = Path("services/i18n.py")
lines = p.read_text(encoding="utf-8").splitlines()
print("lines", len(lines))
for i, ln in enumerate(lines, 1):
    if "_EXTRA" in ln:
        print(f"EXTRA {i}: {ln}")
shown = 0
for i, ln in enumerate(lines, 1):
    if any(k in ln for k in ("своп", "dedust", "газ", "назад", "вернул", "отклон")):
        print(f"{i}: {ln}")
        shown += 1
        if shown > 60:
            print("...")
            break
