#!/usr/bin/env bash
set -e
cd /opt/pumprdr
python3 tools/i18n_gate.py
python3 -m py_compile tg.py services/*.py
systemctl restart pumprdr
sleep 4
systemctl is-active pumprdr
journalctl -u pumprdr -n 8 --no-pager

systemctl restart pumprdr
