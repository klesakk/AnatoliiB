# fix34.py - full localization sweep: word fallback + self-audit
# -*- coding: utf-8 -*-
import re, pathlib, py_compile, sys, importlib

I18N = pathlib.Path('services/i18n.py')
TG = pathlib.Path('tg.py')

WF = r"""

# == WORDFALLBACK ==
_PAIRS = [
("баланс","balance","余额","saldo","bakiye"),
("кошел","wallet","钱包","cartera","cüzdan"),
("адрес","address","地址","dirección","adres"),
("пополн","deposit","充值","depositar","yatır"),
("вывест","withdraw","提现","retirar","çek"),
("перевод","transfer","转账","transferencia","transfer"),
("отправ","send","发送","enviar","gönder"),
("получ","receive","接收","recibir","al"),
("позиц","position","仓位","posición","pozisyon"),
("открыт","open","开仓","abrir","aç"),
("закрыт","close","平仓","cerrar","kapat"),
("куп","buy","买入","comprar","al"),
("прода","sell","卖出","vender","sat"),
("цена","price","价格","precio","fiyat"),
("объём","volume","成交量","volumen","hacim"),
("объем","volume","成交量","volumen","hacim"),
("ликвидн","liquidity","流动性","liquidez","likidite"),
("ликв","liq.","流动性","liq.","likidite"),
("ликвидац","liquidation","清算","liquidación","tasfiye"),
("капитализ","market cap","市值","capitalización","piyasa değeri"),
("держател","holders","持有者","tenedores","sahipler"),
("возраст","age","年龄","edad","yaş"),
("график","chart","图表","gráfico","grafik"),
("обзор","scan","扫描","escaneo","tarama"),
("токен","token","代币","token","token"),
("монет","coin","币","moneda","coin"),
("сделк","trade","交易","operación","işlem"),
("истори","history","历史","historial","geçmiş"),
("настро","settings","设置","ajustes","ayarlar"),
("стоп-лосс","stop-loss","止损","stop-loss","stop-loss"),
("стоп","stop","止损","stop","stop"),
("тейк","take-profit","止盈","take-profit","take-profit"),
("профит","profit","利润","ganancia","kâr"),
("лимит","limit","限额","límite","limit"),
("дневн","daily","每日","diario","günlük"),
("макс","max","最大","máx","maks"),
("процент","percent","百分比","porcentaje","yüzde"),
("сумм","amount","金额","cantidad","miktar"),
("ввест","enter","输入","introducir","gir"),
("свой","custom","自定义","personalizado","özel"),
("значени","value","值","valor","değer"),
("сохран","save","保存","guardar","kaydet"),
("назад","back","返回","atrás","geri"),
("отмен","cancel","取消","cancelar","iptal"),
("подтверд","confirm","确认","confirmar","onayla"),
("готов","done","完成","hecho","tamam"),
("главн","main","主","principal","ana"),
("меню","menu","菜单","menú","menü"),
("терминал","terminal","终端","terminal","terminal"),
("снайп","snipe","狙击","snipe","snipe"),
("копитрейд","copytrade","跟单","copytrade","copytrade"),
("реферал","referral","推荐","referido","referans"),
("реф","ref","推荐","ref","ref"),
("комисси","commission","佣金","comisión","komisyon"),
("наград","reward","奖励","recompensa","ödül"),
("выплат","payout","提现","pago","ödeme"),
("модератор","moderator","版主","moderador","moderatör"),
("поддержк","support","支持","soporte","destek"),
("вопрос","question","问题","pregunta","soru"),
("гайд","guide","指南","guía","rehber"),
("руководств","guide","指南","guía","rehber"),
("язык","language","语言","idioma","dil"),
("русск","Russian","俄语","ruso","Rusça"),
("английск","English","英语","inglés","İngilizce"),
("китайск","Chinese","中文","chino","Çince"),
("испанск","Spanish","西班牙语","español","İspanyolca"),
("турецк","Turkish","土耳其语","turco","Türkçe"),
("ошибк","error","错误","error","hata"),
("успешн","success","成功","éxito","başarılı"),
("ожидан","pending","等待","pendiente","bekliyor"),
("загрузк","loading","加载","cargando","yükleniyor"),
("недоступн","unavailable","不可用","no disponible","kullanılamaz"),
("сеть","network","网络","red","ağ"),
("солана","Solana","Solana","Solana","Solana"),
("бумажн","paper","模拟","papel","kağıt"),
("режим","mode","模式","modo","mod"),
("авто","auto","自动","auto","otomatik"),
("трейл","trailing","追踪","trailing","takip"),
("ордер","order","订单","orden","emir"),
("фильтр","filter","筛选","filtro","filtre"),
("минимальн","minimum","最小","mínimo","minimum"),
("максимальн","maximum","最大","máximo","maksimum"),
("прибыл","profit","利润","ganancia","kâr"),
("убыт","loss","亏损","pérdida","zarar"),
("вход","entry","入场","entrada","giriş"),
("выход","exit","出场","salida","çıkış"),
("количеств","quantity","数量","cantidad","miktar"),
("доступн","available","可用","disponible","mevcut"),
("свободн","free","空闲","libre","serbest"),
("резерв","reserve","储备","reserva","rezerv"),
("всего","total","总计","total","toplam"),
("потрачен","spent","已花费","gastado","harcanan"),
("получен","received","已收到","recibido","alınan"),
("средн","average","平均","promedio","ortalama"),
("текущ","current","当前","actual","güncel"),
("итог","total","总计","total","toplam"),
("статист","stats","统计","estadísticas","istatistik"),
("профил","profile","资料","perfil","profil"),
("уровен","level","等级","nivel","seviye"),
("депозит","deposit","充值","depósito","depozito"),
("счет","account","账户","cuenta","hesap"),
("время","time","时间","tiempo","zaman"),
("сегодня","today","今天","hoy","bugün"),
("сейчас","now","现在","ahora","şimdi"),
("быстр","fast","快","rápido","hızlı"),
("включ","on","开","activar","aç"),
("выключ","off","关","desactivar","kapat"),
("измен","change","更改","cambiar","değiştir"),
("удал","delete","删除","eliminar","sil"),
("добав","add","添加","añadir","ekle"),
("созда","create","创建","crear","oluştur"),
("импорт","import","导入","importar","içe aktar"),
("копиров","copy","复制","copiar","kopyala"),
("ссылк","link","链接","enlace","bağlantı"),
("приглаш","invite","邀请","invitar","davet"),
("друг","friend","好友","amigo","arkadaş"),
("заработ","earnings","收益","ganancias","kazanç"),
("активн","active","活跃","activo","aktif"),
("все","all","全部","todo","tümü"),
("ещё","more","更多","más","daha"),
("уже","already","已经","ya","zaten"),
("только","only","仅","solo","sadece"),
("очень","very","很","muy","çok"),
("мало","low","低","bajo","az"),
("много","many","多","mucho","çok"),
("данн","data","数据","datos","veri"),
("нет","no","无","no","yok"),
("да","yes","是","sí","evet"),
("или","or","或","o","veya"),
("для","for","为","para","için"),
("от","from","从","de","den"),
("до","to","到","a","e"),
("на","on","在","en","üzerinde"),
("по","by","按","por","ile"),
("и","and","和","y","ve"),
("с","with","与","con","ile"),
("в","in","在","en","içinde"),
("не","not","不","no","değil"),
("покупк","purchase","购买","compra","alım"),
("продаж","sale","出售","venta","satış"),
("аналитик","analytics","分析","análisis","analitik"),
("мгновен","instant","即时","instantáneo","anında"),
("безопасн","secure","安全","seguro","güvenli"),
("смарт","smart","智能","inteligente","akıllı"),
("контракт","contract","合约","contrato","sözleşme"),
("аудит","audit","审计","auditoría","denetim"),
("рейтинг","rating","评分","calificación","puan"),
("тренд","trend","趋势","tendencia","trend"),
("сигнал","signal","信号","señal","sinyal"),
("обновлен","update","更新","actualización","güncelleme"),
("проверк","check","检查","verificación","kontrol"),
("доход","income","收入","ingreso","gelir"),
("инвест","invest","投资","invertir","yatırım"),
("старт","start","开始","inicio","başlat"),
("приветств","welcome","欢迎","bienvenido","hoş geldin"),
("добро пожаловать","welcome","欢迎","bienvenido","hoş geldin"),
("недостаточн","insufficient","不足","insuficiente","yetersiz"),
("средств","funds","资金","fondos","bakiye"),
("неверн","invalid","无效","inválido","geçersiz"),
("формат","format","格式","formato","format"),
("попробу","try","尝试","intentar","dene"),
("снова","again","再","otra vez","tekrar"),
("позже","later","稍后","más tarde","sonra"),
("подожд","wait","等待","espera","bekle"),
("секунд","sec","秒","seg","sn"),
("минут","min","分","min","dk"),
("час","hour","小时","hora","saat"),
("дней","days","天","días","gün"),
("недел","week","周","semana","hafta"),
("месяц","month","月","mes","ay"),
("год","year","年","año","yıl"),
]

_WORDS = {"en":{}, "zh":{}, "es":{}, "tr":{}}
for _s,_en,_zh,_es,_tr in _PAIRS:
    _WORDS["en"][_s]=_en; _WORDS["zh"][_s]=_zh; _WORDS["es"][_s]=_es; _WORDS["tr"][_s]=_tr

_TOK = re.compile(r"[А-Яа-яЁё][А-Яа-яЁё\-]*")

def _tr_token(tok, lang):
    low = tok.lower().replace("ё", "е")
    d = _WORDS.get(lang) or {}
    r = d.get(low)
    if r is None:
        for k in range(len(low), 2, -1):
            if low[:k] in d:
                r = d[low[:k]]
                break
    if r is None:
        return tok
    if len(tok) > 1 and tok.isupper():
        return r.upper()
    if tok[:1].isupper():
        return r[:1].upper() + r[1:]
    return r

def _words_pass(text, lang):
    return _TOK.sub(lambda m: _tr_token(m.group(0), lang), text)

_ORIG_LOCALIZE = localize

def localize(text, lang=None):
    try:
        out = _ORIG_LOCALIZE(text, lang) if lang else _ORIG_LOCALIZE(text)
    except TypeError:
        out = _ORIG_LOCALIZE(text)
    if not isinstance(out, str):
        return out
    lg = lang
    if not lg:
        try:
            lg = CUR.get("v")
        except Exception:
            lg = None
    if lg and lg != "ru" and re.search("[А-Яа-яЁё]", out):
        out = _words_pass(out, lg)
    out = re.sub(r"\?{2,}", "?", out)
    out = re.sub(r"!{2,}", "!", out)
    return out
"""

src = I18N.read_text(encoding='utf-8')
if '# == WORDFALLBACK ==' in src:
    print('i18n: already patched')
else:
    I18N.write_text(src.rstrip() + '\n\n' + WF, encoding='utf-8')
    print('i18n: word fallback appended')

py_compile.compile('services/i18n.py', doraise=True)
print('i18n compiles OK')

CYR = re.compile('[А-Яа-яЁё]')
pat = re.compile(r'"([^"\n]{1,140})"' + r"|'([^'\n]{1,140})'")
if not TG.exists():
    print('tg.py not found'); raise SystemExit
txt = TG.read_text(encoding='utf-8')
strs = []
for a, b in pat.findall(txt):
    s = a or b
    if CYR.search(s):
        strs.append(s)
uniq = list(dict.fromkeys(strs))
print('unique russian literals in tg.py:', len(uniq))

sys.path.insert(0, '.')
try:
    i18n = importlib.import_module('services.i18n')
except Exception as e:
    print('cannot import i18n:', e); raise SystemExit

left = []
for lang in ('zh', 'es', 'tr', 'en'):
    bad = []
    for s in uniq:
        try:
            r = i18n.localize(s, lang)
        except Exception:
            r = s
        if CYR.search(r):
            bad.append(s)
    print(f'{lang}: untranslated {len(bad)}')
    left += bad

left = list(dict.fromkeys(left))
pathlib.Path('todo_ru.txt').write_text('\n'.join(left), encoding='utf-8')
print('leftovers written to todo_ru.txt:', len(left))
for s in left[:60]:
    print('  ', s)
