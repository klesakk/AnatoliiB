import pathlib

P = pathlib.Path("services/i18n.py")
s = P.read_text(encoding="utf-8")

ADD = r'''
PAIRS = [
 ('источников', {'en': 'sources', 'zh': '来源', 'es': 'fuentes', 'tr': 'kaynaklar'}),
 ('кошельков-источников', {'en': 'source wallets', 'zh': '来源钱包', 'es': 'carteras origen', 'tr': 'kaynak cüzdanlar'}),
 ('проиндексирована', {'en': 'indexed', 'zh': '已索引', 'es': 'indexada', 'tr': 'endekslendi'}),
 ('источники', {'en': 'sources', 'zh': '来源', 'es': 'fuentes', 'tr': 'kaynaklar'}),
 ('поймал', {'en': 'caught', 'zh': '抓到', 'es': 'atrapó', 'tr': 'yakaladı'}),
 ('кошелька-источника', {'en': 'source wallet', 'zh': '来源钱包', 'es': 'cartera origen', 'tr': 'kaynak cüzdan'}),
 ('пришёл', {'en': 'arrived', 'zh': '到达', 'es': 'llegó', 'tr': 'geldi'}),
 ('списке', {'en': 'list', 'zh': '列表', 'es': 'lista', 'tr': 'listede'}),
 ('зачисление', {'en': 'deposit', 'zh': '充值', 'es': 'depósito', 'tr': 'yatırma'}),
 ('Автоматические', {'en': 'Automatic', 'zh': '自动', 'es': 'Automáticas', 'tr': 'Otomatik'}),
 ('открытым', {'en': 'open', 'zh': '未平', 'es': 'abiertas', 'tr': 'açık'}),
 ('позициям', {'en': 'positions', 'zh': '持仓', 'es': 'posiciones', 'tr': 'pozisyonlara'}),
 ('Порог', {'en': 'Threshold', 'zh': '阈值', 'es': 'Umbral', 'tr': 'Eşik'}),
 ('маршрута', {'en': 'route', 'zh': '路由', 'es': 'ruta', 'tr': 'rota'}),
 ('метод', {'en': 'method', 'zh': '方法', 'es': 'método', 'tr': 'yöntem'}),
 ('этом', {'en': 'this', 'zh': '这个', 'es': 'este', 'tr': 'bu'}),
 ('геттере', {'en': 'getter', 'zh': '取值器', 'es': 'getter', 'tr': 'getter'}),
 ('вне', {'en': 'out of', 'zh': '超出', 'es': 'fuera', 'tr': 'dışında'}),
 ('диапазона', {'en': 'range', 'zh': '范围', 'es': 'rango', 'tr': 'aralık'}),
 ('кривой', {'en': 'curve', 'zh': '曲线', 'es': 'curva', 'tr': 'eğri'}),
 ('контракт', {'en': 'contract', 'zh': '合约', 'es': 'contrato', 'tr': 'sözleşme'}),
 ('отвечает', {'en': 'responds', 'zh': '响应', 'es': 'responde', 'tr': 'yanıtlıyor'}),
 ('котировка', {'en': 'quote', 'zh': '报价', 'es': 'cotización', 'tr': 'kotasyon'}),
 ('влезает', {'en': 'fits', 'zh': '装得下', 'es': 'cabe', 'tr': 'sığmıyor'}),
 ('пустые', {'en': 'empty', 'zh': '空', 'es': 'vacíos', 'tr': 'boş'}),
 ('резервы', {'en': 'reserves', 'zh': '储备', 'es': 'reservas', 'tr': 'rezervler'}),
 ('холд', {'en': 'hold', 'zh': '持有', 'es': 'hold', 'tr': 'tut'}),
 ('свечи', {'en': 'candles', 'zh': '蜡烛图', 'es': 'velas', 'tr': 'mumlar'}),
 ('собираются', {'en': 'are gathering', 'zh': '正在收集', 'es': 'se recopilan', 'tr': 'toplanıyor'}),
 ('налог', {'en': 'tax', 'zh': '税', 'es': 'impuesto', 'tr': 'vergi'}),
 ('исполнена', {'en': 'executed', 'zh': '已执行', 'es': 'ejecutada', 'tr': 'uygulandı'}),
 ('контракту', {'en': 'contract', 'zh': '合约', 'es': 'contrato', 'tr': 'sözleşmeye'}),
 ('ищем', {'en': 'looking for', 'zh': '寻找', 'es': 'buscamos', 'tr': 'arıyoruz'}),
 ('обратно', {'en': 'back', 'zh': '返回', 'es': 'de vuelta', 'tr': 'geri'}),
 ('исходящие', {'en': 'outgoing', 'zh': '外发', 'es': 'salientes', 'tr': 'giden'}),
 ('деплои', {'en': 'deploys', 'zh': '部署', 'es': 'despliegues', 'tr': 'dağıtımlar'}),
 ('мастера', {'en': 'master', 'zh': '主合约', 'es': 'del maestro', 'tr': 'ana'}),
 ('минтинтов', {'en': 'mint intents', 'zh': '铸币意图', 'es': 'mint intents', 'tr': 'mint niyetleri'}),
 ('дубликат', {'en': 'duplicate', 'zh': '重复', 'es': 'duplicado', 'tr': 'kopya'}),
 ('определить', {'en': 'determine', 'zh': '确定', 'es': 'determinar', 'tr': 'belirlemek'}),
 ('нода', {'en': 'node', 'zh': '节点', 'es': 'nodo', 'tr': 'düğüm'}),
 ('ответила', {'en': 'responded', 'zh': '已响应', 'es': 'respondió', 'tr': 'yanıtladı'}),
 ('вовремя', {'en': 'on time', 'zh': '按时', 'es': 'a tiempo', 'tr': 'zamanında'}),
 ('включи', {'en': 'turn on', 'zh': '开启', 'es': 'activa', 'tr': 'aç'}),
 ('пресейл', {'en': 'presale', 'zh': '预售', 'es': 'preventa', 'tr': 'ön satış'}),
 ('причина', {'en': 'reason', 'zh': '原因', 'es': 'razón', 'tr': 'neden'}),
 ('неизвестна', {'en': 'unknown', 'zh': '未知', 'es': 'desconocida', 'tr': 'bilinmiyor'}),
 ('такой', {'en': 'such', 'zh': '这样', 'es': 'tal', 'tr': 'böyle'}),
 ('приняла', {'en': 'accepted', 'zh': '已接受', 'es': 'aceptó', 'tr': 'kabul etti'}),
 ('таймаут', {'en': 'timeout', 'zh': '超时', 'es': 'tiempo agotado', 'tr': 'zaman aşımı'}),
 ('вернулся', {'en': 'returned', 'zh': '已退回', 'es': 'volvió', 'tr': 'geri döndü'}),
 ('рефандом', {'en': 'as a refund', 'zh': '退回', 'es': 'reembolso', 'tr': 'iade'}),
 ('продажу', {'en': 'sale', 'zh': '卖出', 'es': 'venta', 'tr': 'satış'}),
 ('торговой', {'en': 'trading', 'zh': '交易', 'es': 'de trading', 'tr': 'işlem'}),
 ('панели', {'en': 'panel', 'zh': '面板', 'es': 'panel', 'tr': 'panel'}),
 ('Маржинальная', {'en': 'Marginal', 'zh': '边际', 'es': 'Marginal', 'tr': 'Marjinal'}),
 ('Свечи', {'en': 'Candles', 'zh': '蜡烛图', 'es': 'Velas', 'tr': 'Mumlar'}),
 ('собственных', {'en': 'own', 'zh': '自有', 'es': 'propias', 'tr': 'kendi'}),
 ('замеров', {'en': 'measurements', 'zh': '测量', 'es': 'mediciones', 'tr': 'ölçümler'}),
 ('внешней', {'en': 'external', 'zh': '外部', 'es': 'externa', 'tr': 'harici'}),
 ('Стоимость', {'en': 'Value', 'zh': '价值', 'es': 'Valor', 'tr': 'Değer'}),
 ('налога', {'en': 'tax', 'zh': '税', 'es': 'impuesto', 'tr': 'vergi'}),
 ('должен', {'en': 'should', 'zh': '应该', 'es': 'debe', 'tr': 'meli'}),
 ('кривая', {'en': 'curve', 'zh': '曲线', 'es': 'curva', 'tr': 'eğri'}),
 ('затем', {'en': 'then', 'zh': '然后', 'es': 'luego', 'tr': 'sonra'}),
]
for _k, _v in PAIRS:
    _EXTRA[_k.lower()] = _v

_B = []
for _k in _EXTRA:
    _ptn = re.escape(_k)
    if _k and _k[0].isalnum():
        _ptn = r"(?<!\w)" + _ptn
    if _k and _k[-1].isalnum():
        _ptn = _ptn + r"(?!\w)"
    _B.append((len(_k), _ptn))
_B.sort(key=lambda x: -x[0])
_EXTRA_PAT = re.compile("|".join(_p for _, _p in _B), re.I)
'''

if "('кошельков-источников'" not in s:
    s = s + ADD
    P.write_text(s, encoding="utf-8")
    print("i18n ok")
else:
    print("already")
