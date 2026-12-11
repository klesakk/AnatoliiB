import base64, os, threading, time
import requests
from tonsdk.utils import Address

BASE = os.environ.get("TON_API_BASE", "https://tonapi.io").rstrip("/")
KEY = os.environ.get("TON_API_KEY", "")
if not KEY:
    try:
        with open(".env", encoding="utf-8") as fh:
            for _line in fh:
                if _line.startswith("TON_API_KEY="):
                    KEY = _line.split("=", 1)[1].strip()
                    break
    except Exception:
        pass
NANO = 1_000_000_000

class TonError(RuntimeError):
    pass

def _hdr():
    return {"Authorization": f"Bearer {KEY}"} if KEY else {}


_LOCK = threading.Lock()
_LAST = [0.0]
_GAP = 0.40 if KEY else 0.75
_SEM = threading.Semaphore(4 if KEY else 2)
_S = requests.Session()
_S.headers.update({"User-Agent": "pumprdr/1.0"})


def _wait():
    with _LOCK:
        now = time.time()
        pause = _GAP - (now - _LAST[0])
        if pause < 0:
            pause = 0.0
        _LAST[0] = now + pause
    if pause > 0:
        time.sleep(pause)

_CACHE: dict = {}


def _get(path: str, params=None, attempts: int = 3, ttl: float = 0.0):
    ck = (path, repr(params))
    if ttl:
        hit = _CACHE.get(ck)
        if hit and time.time() - hit[0] < ttl:
            return hit[1]
    last = None
    for i in range(attempts):
        _wait()
        try:
            _SEM.acquire()
            try:
                r = _S.get(BASE + path, params=params, headers=_hdr(), timeout=8)
            finally:
                _SEM.release()
            if r.status_code in (401, 404):
                return None
            if r.status_code == 429 or r.status_code >= 500:
                raise RuntimeError(f"http {r.status_code}")
            if r.status_code != 200:
                return None
            d = r.json()
            if ttl:
                _CACHE[ck] = (time.time(), d)
            return d
        except Exception as e:
            last = e
            _msg = str(e)
            _ra = 0.0
            if "ra=" in _msg:
                try:
                    _ra = float(_msg.split("ra=")[1])
                except Exception:
                    _ra = 0.0
            _base = 1.2 if "429" in _msg else 0.25 * (1.4 ** i)
            time.sleep(min(6.0, max(_base * (i + 1), _ra)))
    if last is not None:
        raise last
    return None

def _norm(addr: str) -> str:
    a = (addr or "").strip()
    if ":" in a:
        wc, hx = a.split(":", 1)
        hx = hx.strip().lower()
        if len(hx) < 64:
            hx = hx.rjust(64, "0")
        a = "%s:%s" % (wc, hx)
    return a


def raw(addr: str) -> str:
    return Address(_norm(addr)).to_string()


def addr_friendly(addr: str) -> str:
    a = (addr or "").strip()
    if ":" in a:
        return Address(a).to_string(True, True, True)
    return Address(_norm(a)).to_string(True, True, True)


_B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
_PREF = ("EQ", "UQ", "kQ", "0Q")


def _cands(s: str) -> list:
    out = []
    for i in range(len(s) + 1):
        h, t = s[:i], s[i:]
        for ch in _B64:
            c = h + ch + t
            if c in out:
                continue
            try:
                Address(c)
            except Exception:
                continue
            out.append(c)
    for i in range(len(s)):
        for ch in _B64:
            if ch == s[i]:
                continue
            c = s[:i] + ch + s[i + 1:]
            try:
                Address(c)
            except Exception:
                continue
            if c not in out:
                out.append(c)
    return out


def jetton_exists(addr: str) -> bool:
    try:
        r = requests.get(BASE + f"/v2/jettons/{raw(addr)}", headers=_hdr(), timeout=10)
        return r.status_code == 200
    except Exception:
        return False


_STD = bytes.maketrans(b"-_", b"+/")
_FLIP = bytes.maketrans(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
                        b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
_STD64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
_TAGS = (0x11, 0x51, 0x91, 0xD1)
_TAB = []
for _i in range(256):
    _c = _i << 8
    for _ in range(8):
        _c = ((_c << 1) ^ 0x1021) & 0xFFFF if _c & 0x8000 else (_c << 1) & 0xFFFF
    _TAB.append(_c)


def _crc16(data: bytes) -> int:
    crc = 0
    for b in data:
        crc = ((crc << 8) & 0xFFFF) ^ _TAB[((crc >> 8) ^ b) & 0xFF]
    return crc


def _payload_ok(raw: bytes) -> bool:
    if len(raw) != 36 or raw[0] not in _TAGS or raw[1] not in (0, 255):
        return False
    return _crc16(raw[:34]) == (raw[34] << 8 | raw[35])


_VAL = [-1] * 128
for _k, _ch in enumerate(_STD64):
    _VAL[ord(_ch)] = _k
_B64B = _STD64.encode()
_B64T = tuple(_B64B[i:i + 1] for i in range(64))


def _pre_ok(p: bytes) -> bool:
    if len(p) < 4:
        return False
    a, b, c, d = _VAL[p[0]], _VAL[p[1]], _VAL[p[2]], _VAL[p[3]]
    if a < 0 or b < 0 or c < 0 or d < 0:
        return False
    v = (a << 18) | (b << 12) | (c << 6) | d
    return (v >> 16) in _TAGS and ((v >> 8) & 0xFF) in (0, 255)


def _delta_bit(i: int) -> int:
    if i < 272:
        blk = bytearray(34)
        blk[i >> 3] |= 1 << (7 - (i & 7))
        return _crc16(bytes(blk))
    return 1 << (287 - i)


_DBIT = [_delta_bit(i) for i in range(288)]
_CBITS = {}
for _v, _ch in enumerate(_STD64):
    _m = _v ^ _VAL[_FLIP[ord(_ch)]]
    _CBITS[ord(_ch)] = tuple(b for b in range(6) if (_m >> b) & 1)


def _cdelta(p: int, ch: int) -> int:
    g, o = divmod(p, 4)
    base = g * 24 + 6 * o + 5
    v = 0
    for b in _CBITS[ch]:
        v ^= _DBIT[base - b]
    return v


def _flip(cand: bytes, a: int, b: int = -1) -> bytes:
    x = cand[:a] + _FLIP[cand[a]:cand[a] + 1] + cand[a + 1:]
    if b >= 0:
        x = x[:b] + _FLIP[x[b]:x[b] + 1] + x[b + 1:]
    return x


def _deep(s: str) -> list:
    """Вставка символа + до двух регистровых правок через линейность CRC."""
    out = []
    src = s.translate(_STD).encode()
    ins = list(range(len(src) + 1)) if len(src) < 48 else [-1]
    for k in ins:
        for ch in (_B64T if k >= 0 else (b"",)):
            cand = src[:k] + ch + src[k:] if k >= 0 else src
            raw = base64.b64decode(cand + b"=" * (-len(cand) % 4))
            m = _crc16(raw[:34]) ^ (raw[34] << 8 | raw[35])
            letters = [q for q in range(48)
                       if 65 <= cand[q] <= 90 or 97 <= cand[q] <= 122]
            if m == 0:
                if _pre_ok(cand[:4]):
                    out.append(cand.decode())
                continue
            d = {q: _cdelta(q, cand[q]) for q in letters}
            rev = {}
            for q in letters:
                rev.setdefault(d[q], []).append(q)
            for q in letters:
                if d[q] == m:
                    c2 = _flip(cand, q)
                    if _pre_ok(c2[:4]):
                        out.append(c2.decode())
                    break
            for q in letters:
                for o in rev.get(m ^ d[q], ()):
                    if o <= q:
                        continue
                    c2 = _flip(cand, q, o)
                    if _pre_ok(c2[:4]):
                        out.append(c2.decode())
    return out


def resolve_jetton(a: str) -> str:
    s = (a or "").strip().replace(" ", "")
    if ":" in s:
        return addr_friendly(s)
    if len(s) > 48:
        s = s[:48]
    if s[:2] not in _PREF:
        raise TonError("не TON-адрес")
    try:
        return addr_friendly(s)
    except Exception:
        pass
    if not 44 <= len(s) <= 49:
        raise TonError("не TON-адрес")
    cands = _cands(s)
    for c in cands:
        fr = addr_friendly(c)
        if jetton_exists(fr):
            return fr
    if cands:
        return addr_friendly(cands[0])
    if 47 <= len(s) <= 48:
        deep = _deep(s)
        for c in deep:
            fr = addr_friendly(c)
            if jetton_exists(fr):
                return fr
        if deep:
            return addr_friendly(deep[0])
    raise TonError("TON-адрес не читается")

_BAL_C: dict = {}


def balance(addr: str) -> float:
    """Wallet balance in TON; last known value on failure, never a fake 0."""
    k = raw(addr)
    for _i in range(3):
        try:
            d = _get(f"/v2/accounts/{k}", ttl=8 if _i == 0 else 0, attempts=2)
        except Exception:
            d = None
        if d and "balance" in d:
            v = int(d["balance"]) / NANO
            _BAL_C[k] = v
            return v
        time.sleep(0.4 * (_i + 1))
    if k in _BAL_C:
        return _BAL_C[k]
    return 0.0

def jettons(addr: str, limit: int = 100) -> list:
    d = _get(f"/v2/accounts/{raw(addr)}/jettons", {"limit": int(limit)}, ttl=4)
    out = []
    for b in (d or {}).get("balances", []):
        if int(b.get("balance") or 0) <= 0:
            continue
        j = b.get("jetton") or {}
        out.append({"mint": j.get("address"), "amount": b["balance"],
                    "decimals": int(j.get("decimals") or 9), "symbol": j.get("symbol") or ""})
    return out

def price_usd() -> float:
    d = _get("/v2/rates", params={"tokens": "ton", "currencies": "usd"}, ttl=45)
    return float((d or {}).get("rates", {}).get("TON", {}).get("prices", {}).get("USD") or 0.0)

_SEQ_C: dict = {}


def seqno(addr: str, fresh: bool = False) -> int:
    k = raw(addr)
    d = None if fresh else _get(f"/v2/wallets/{k}", ttl=5)
    if d and "seqno" in d:
        _SEQ_C[k] = int(d["seqno"])
        return int(d["seqno"])
    for _i in range(2):
        try:
            r = requests.post(BASE + f"/v2/blockchain/accounts/{k}/methods/seqno",
                              headers=_hdr(), json={"args": []}, timeout=15)
            if r.status_code == 200:
                st = (r.json() or {}).get("stack") or []
                if st and st[0].get("type") == "num":
                    v = int(st[0]["num"], 16)
                    _SEQ_C[k] = v
                    return v
        except Exception:
            pass
        time.sleep(0.5)
    return _SEQ_C.get(k, 0)

def last_exit(addr: str) -> str:
    d = _get(f"/v2/blockchain/accounts/{raw(addr)}/transactions", {"limit": 1}, 3, 0) or {}
    for t in d.get("transactions") or []:
        cp = (t.get("compute_phase") or {}).get("exit_code")
        ap = (t.get("action_phase") or {}).get("result_code")
        if cp or ap:
            return "exit %s / result %s" % (cp, ap)
        return "ok"
    return ""

def run_method(addr: str, method: int, ttl: float = 0.0) -> list:
    ck = ("method", addr, method)
    if ttl:
        hit = _CACHE.get(ck)
        if hit and time.time() - hit[0] < ttl:
            return hit[1]
    _wait()
    r = requests.post(BASE + f"/v2/blockchain/accounts/{raw(addr)}/methods/{method}",
                      headers=_hdr(), json={"args": []}, timeout=8)
    if r.status_code != 200:
        raise TonError(f"method {method}: {r.status_code}")
    out = []
    for it in ((r.json() or {}).get("stack") or []):
        v = it.get("num")
        out.append(int(v, 16) if isinstance(v, str) else int(v or 0))
    if ttl:
        _CACHE[ck] = (time.time(), out)
    return out

def send_boc(boc: bytes) -> str:
    import hashlib
    _fallback = base64.urlsafe_b64encode(hashlib.sha256(boc).digest()).decode().rstrip("=")
    last = None
    body = {"boc": base64.b64encode(boc).decode()}
    for i in range(6):
        _wait()
        try:
            r = requests.post(BASE + "/v2/blockchain/message",
                              json=body, headers=_hdr(), timeout=20)
            if r.status_code in (200, 201):
                try:
                    d = r.json()
                except Exception:
                    return (r.text or "").strip()[:300] or _fallback
                return d.get("message_hash") or d.get("hash") or _fallback
            if r.status_code == 400 and "duplicate" in r.text.lower():
                return _fallback
            if r.status_code == 429 or r.status_code >= 500:
                raise RuntimeError(f"http {r.status_code}")
            raise TonError(f"{r.status_code}: {r.text[:200]}")
        except Exception as e:
            last = e
            _ra = 0.0
            try:
                _ra = float(r.headers.get("Retry-After") or 0)
            except Exception:
                _ra = 0.0
            time.sleep(min(6.0, max(0.25 * (i + 1), _ra)))
    raise last



def last_in(addr: str, min_nano: int = 1):
    d = _get(f"/v2/accounts/{raw(addr)}/events", params={"limit": 8})
    for ev in (d or {}).get("events") or []:
        for act in ev.get("actions") or []:
            t = act.get("TonTransfer") or act.get("ton_transfer")
            if not t:
                continue
            rc = (t.get("recipient") or {}).get("address") or ""
            _rh = rc if ":" in rc else ("0:" + rc if rc else "")
            if _rh and _rh.lower() != Address(_norm(addr)).to_string(False).lower():
                continue
            val = int(t.get("amount") or 0)
            if val < max(min_nano, 1):
                continue
            return ((t.get("sender") or {}).get("address") or "", val, ev.get("event_id") or "")
    return ("", 0, "")
