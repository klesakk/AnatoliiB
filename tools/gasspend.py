#!/usr/bin/env python3
"""Net burned TON по свопам кошелька.

Суммирует out на роутер/вольт DeDust, вычитает рефанды 0xffffffff и excess
0xd53276db, печатает net по каждой tx и итог.
PYTHONPATH=. ./.venv/bin/python tools/gasspend.py [addr] [limit]
"""
import sys
import time
import services.ton as ton

WALLET = sys.argv[1] if len(sys.argv) > 1 else "EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp"
LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 40
ROUTER = "0:dae153a74d894bbc32748198cd626e4f5df4a69ad2fa56ce80fc2644b5708d20"
VAULT_TON = "0:a62e788fb042f86df044eb1205e0fc7695c227a164b65895b834f1eb29de570b"
REFUND = (0xFFFFFFFF, 0xD53276DB)
NANO = 1_000_000_000


def op(im):
    v = (im or {}).get("op_code")
    try:
        return int(v, 16) if isinstance(v, str) else int(v if v is not None else -1)
    except Exception:
        return -1


def dst(m):
    return (((m or {}).get("destination") or {}).get("address") or "").lower()


def main():
    acc = ton.raw(ton.addr_friendly(WALLET))
    d = ton._get("/v2/blockchain/accounts/%s/transactions" % acc,
                 {"limit": LIMIT}, 3, 0) or {}
    txs = list(reversed(d.get("transactions") or []))
    if not txs:
        print("нет транзакций по кошельку")
        return
    burned = refund = 0
    for t in txs:
        ut = int(t.get("utime") or 0)
        out = sum(int(m.get("value") or 0) for m in (t.get("out_msgs") or [])
                  if dst(m) in (ROUTER, VAULT_TON))
        im = t.get("in_msg") or {}
        back = int(im.get("value") or 0) if op(im) in REFUND else 0
        burned += out
        refund += back
        if out or back:
            print("%s  out %.4f  back %.4f  net %+.4f  %s"
                  % (time.strftime("%H:%M:%S", time.gmtime(ut)), out / NANO,
                     back / NANO, (out - back) / NANO, (t.get("hash") or "")[:12]))
    net = burned - refund
    print("-" * 50)
    print("out %.4f  back %.4f  NET BURNED %.4f TON за %d tx"
          % (burned / NANO, refund / NANO, net / NANO, len(txs)))
    print("на своп: %.4f TON" % (net / NANO / max(1, len(txs))))


main()
