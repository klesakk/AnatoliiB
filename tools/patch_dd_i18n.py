p = "services/i18n.py"
s = open(p).read()
anchor = '"жетоны не пришли, ton вернулся рефандом": {"en": "tokens did not arrive, TON was refunded", "zh": "代币未到账，TON 已退回", "es": "los tokens no llegaron, TON fue reembolsado", "tr": "token gelmedi, TON iade edildi"},'
assert s.count(anchor) == 1
add = (anchor + "\n"
       + '"нет вольта для жетона": {"en": "no vault for the jetton", "zh": "没有该代币的保管库", "es": "no hay bóveda para el jetón", "tr": "jeton için kasa yok"},\n'
       + '"ton не пришёл от продажи dedust": {"en": "TON did not arrive from the dedust sale", "zh": "DeDust 卖出未收到 TON", "es": "el TON no llegó de la venta en dedust", "tr": "dedust satışından TON gelmedi"},')
s = s.replace(anchor, add)
open(p, "w").write(s)
print("patched")
