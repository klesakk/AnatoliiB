#!/usr/bin/env bash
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
