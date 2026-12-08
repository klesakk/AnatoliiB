"""Resolve the curve contract from mint events when operations are numeric.

Run: ./.venv/bin/python tools/curveres.py
"""
import io

P = "services/ton_trading.py"
s = io.open(P, encoding="utf-8").read()

a = "    except Exception:\n        pass\n    for h in cand:\n"
assert s.count(a) == 1, "anchor: %d" % s.count(a)

BLOCK = '''    except Exception:
        pass
    if not cand:
        try:
            r2 = requests.get("https://tonapi.io/v2/accounts/%s/events" % mint,
                              params={"limit": 60}, timeout=10, headers=ton._hdr())
            if r2.status_code == 200:
                cnt: dict = {}
                for e in (r2.json() or {}).get("events") or []:
                    for a in e.get("actions") or []:
                        c0 = ((a.get("SmartContractExec") or {}).get("contract")) or {}
                        ad = c0.get("address") or ""
                        if ad and not c0.get("is_wallet"):
                            cnt[ad] = cnt.get(ad, 0) + 1
                if cnt:
                    b0 = max(cnt, key=lambda k: cnt[k])
                    _PRESALE[mint] = (time.time(), b0)
                    return b0
        except Exception:
            pass
    for h in cand:
'''
s = s.replace(a, BLOCK)
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
