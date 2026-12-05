import sys, os, json
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import services.tokeninfo as TI
try:
    raw = TI._gt("not", "ton")
    print("COUNT", len(raw))
    for it in raw[:2]:
        print(json.dumps(it, ensure_ascii=False)[:1200])
except Exception as e:
    print("GT ERR", type(e).__name__, e)
print("SEARCH", json.dumps(TI.search("not", 2, "ton"), ensure_ascii=False, default=str)[:900])
