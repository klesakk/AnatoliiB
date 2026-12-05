from pathlib import Path

p = Path("services/i18n.py")
s = p.read_text(encoding="utf-8")
a = "_EXTRA = {\n"
assert s.count(a) == 1, s.count(a)
new = (
    '    "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440": {"en": "deployer", "zh": "\u90e8\u7f72\u8005", "es": "desplegador", "tr": "da\u011f\u0131t\u0131c\u0131"},\n'
    '    "\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440\u0430": {"en": "deployer\'s", "zh": "\u90e8\u7f72\u8005\u7684", "es": "del desplegador", "tr": "da\u011f\u0131t\u0131c\u0131n\u0131n"},\n'
    '    "\u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0430-\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440\u0430": {"en": "deployer wallet", "zh": "\u90e8\u7f72\u8005\u94b1\u5305", "es": "cartera del desplegador", "tr": "da\u011f\u0131t\u0131c\u0131 c\u00fc\u00e7dan\u0131"},\n'
    '    "\u0441\u0438\u0433\u043d\u0430\u043b\u0443": {"en": "signal", "zh": "\u4fe1\u53f7", "es": "se\u00f1al", "tr": "sinyal"},\n'
    '    "\u0432\u0445\u043e\u0434 \u043f\u043e \u0441\u0438\u0433\u043d\u0430\u043b\u0443": {"en": "entry on signal", "zh": "\u6309\u4fe1\u53f7\u5165\u573a", "es": "entrada por se\u00f1al", "tr": "sinyalle giri\u015f"},\n'
    '    "\u043c\u0438\u043d\u0442": {"en": "mint", "zh": "\u94f8\u9020", "es": "acu\u00f1aci\u00f3n", "tr": "mint"},\n'
    '    "\u0441\u043d\u0430\u0439\u043f \u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440\u0430": {"en": "deployer snipe", "zh": "\u90e8\u7f72\u8005\u72d9\u51fb", "es": "snipe del desplegador", "tr": "da\u011f\u0131t\u0131c\u0131 snipe"},\n'
    '    "\u0441\u043d\u0430\u0439\u043f \u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440\u0430 \u043d\u0435 \u0438\u0441\u043f\u043e\u043b\u043d\u0435\u043d": {"en": "deployer snipe not executed", "zh": "\u90e8\u7f72\u8005\u72d9\u51fb\u672a\u6267\u884c", "es": "snipe del desplegador no ejecutado", "tr": "da\u011f\u0131t\u0131c\u0131 snipe\'\u0131 ger\u00e7ekle\u015fmedi"},\n'
    '    "\u043c\u0438\u043d\u0442 \u043e\u0442 \u043a\u043e\u0448\u0435\u043b\u044c\u043a\u0430-\u0434\u0435\u043f\u043b\u043e\u0439\u0435\u0440\u0430, \u0432\u0445\u043e\u0434 \u043f\u043e \u0441\u0438\u0433\u043d\u0430\u043b\u0443": {"en": "mint from the deployer wallet, entry on signal", "zh": "\u6765\u81ea\u90e8\u7f72\u8005\u94b1\u5305\u7684\u94f8\u9020\uff0c\u6309\u4fe1\u53f7\u5165\u573a", "es": "acu\u00f1aci\u00f3n desde la cartera del desplegador, entrada por se\u00f1al", "tr": "da\u011f\u0131t\u0131c\u0131 c\u00fczdan\u0131ndan mint, sinyalle giri\u015f"},\n'
)
s = s.replace(a, a + new)
p.write_text(s, encoding="utf-8")
print("ok")
