import pathlib

# 1) лимиты: единица TON
P = pathlib.Path("services/limits.py")
s = P.read_text(encoding="utf-8")
old = '''        raise ValueError(f"дневной лимит: потрачено {used / 1e9:.4f} из {limit / 1e9:.4f} SOL")'''
assert s.count(old) == 1, "limits"
s = s.replace(old, '''        raise ValueError(f"дневной лимит: потрачено {used / 1e9:.4f} из {limit / 1e9:.4f} TON")''')
P.write_text(s, encoding="utf-8")
print("limits ok")

# 2) двойной импорт
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = "\nimport services.engines as engines\n\nlogging.basicConfig"
assert s.count(old) == 1, "dup import"
s = s.replace(old, "\nlogging.basicConfig")
P.write_text(s, encoding="utf-8")
print("import ok")

# 3) requirements.txt: UTF-16 -> UTF-8
P = pathlib.Path("requirements.txt")
raw = P.read_bytes()
try:
    txt = raw.decode("utf-16")
except Exception:
    txt = raw.decode("utf-8")
P.write_text(txt.replace("\r\n", "\n").lstrip("\ufeff"), encoding="utf-8")
print("requirements ok")

# 4) deploy.sh: один рестарт, падение видно
P = pathlib.Path("deploy.sh")
P.write_text('''#!/usr/bin/env bash
set -euo pipefail
cd /opt/pumprdr

python3 tools/i18n_gate.py
python3 -m py_compile tg.py services/*.py

systemctl restart pumprdr
sleep 4

if ! systemctl is-active --quiet pumprdr; then
    echo "DEPLOY FAIL: сервис не поднялся"
    journalctl -u pumprdr -n 40 --no-pager
    exit 1
fi

echo "DEPLOY OK"
journalctl -u pumprdr -n 8 --no-pager
''', encoding="utf-8")
print("deploy ok")
