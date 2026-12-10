p = "tg.py"
s = open(p).read()
old = "import logging, json, logging, os, re, time"
assert s.count(old) == 1
s = s.replace(old, "import logging, json, logging, os, re, time, requests")
open(p, "w").write(s)
print("patched")
