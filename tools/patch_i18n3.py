p = "services/i18n.py"
s = open(p).read()
anchor = '"нет вольта для жетона": {"en": "no vault for the jetton", "zh": "没有该代币的保管库", "es": "no hay bóveda para el jetón", "tr": "jeton için kasa yok"},'
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + '\n"вольта": {"en": "vault", "zh": "保管库", "es": "bóveda", "tr": "kasa"},')
open(p, "w").write(s)
print("patched")
