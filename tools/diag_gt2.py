import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import services.tokeninfo as TI
print("QUOTE_FN", TI.quote, TI.quote("not"))
print("URL", TI.GT_SEARCH.format(TI.quote("not"), "ton"))
r = TI.requests.get(TI.GT_SEARCH.format(TI.quote("not"), "ton"), headers=TI.GTH, timeout=8)
print("STATUS", r.status_code, len(r.text))
print("GT_LEN", len(TI._gt("not", "ton")))
