import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import requests
import services.chart as C

p = C.resolve("EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT", "ton")
print("pool", p[:12])
u = C.BASE.format("ton", p, "minute")
for agg, lim in ((5, 90), (5, 1000), (15, 100), (60, 90), (60, 100), (240, 4)):
    try:
        r = requests.get(u, params={"aggregate": agg, "limit": lim},
                         headers={"Accept": "application/json"}, timeout=12)
        n = 0
        try:
            n = len((((r.json() or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list") or [])
        except Exception:
            pass
        print("minute/%s limit=%s -> %s rows=%s" % (agg, lim, r.status_code, n))
    except Exception as e:
        print("minute/%s limit=%s -> ERR %s" % (agg, lim, str(e)[:60]))
