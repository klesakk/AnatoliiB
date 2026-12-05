import re
from pathlib import Path

p = Path("services/engines.py")
s = p.read_text(encoding="utf-8")

for rx in (r'[ \t]*print\("SKIP [^\n]*\n',
           r'[ \t]*print\("dep ", a\[:10\][^\n]*\n',
           r'[ \t]*print\("snipe pools"[^\n]*\n'):
    s, n = re.subn(rx, "", s)
    print(rx, n)

p.write_text(s, encoding="utf-8")
