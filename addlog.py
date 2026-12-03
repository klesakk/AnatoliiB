p = "tg.py"
s = open(p, encoding="utf-8").read()
if "basicConfig" not in s:
    s = s.replace("cfg = config.load()", "import logging\nlogging.basicConfig(level=logging.INFO)\n\ncfg = config.load()")
    open(p, "w", encoding="utf-8").write(s)
print("ok")
