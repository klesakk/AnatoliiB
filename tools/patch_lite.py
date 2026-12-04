import pathlib

T = pathlib.Path("services/ton_trading.py")
s = T.read_text(encoding="utf-8")
if "def run_get(" in s:
    print("already patched")
    raise SystemExit(0)

old = '''def bonding_data(mint: str) -> list:
    d = ton.run_method(mint, CURVE_GET, ttl=3)
    if not d or len(d) < 7:
        raise SwapError("get_bonding_data не отвечает")
    return d
'''
assert s.count(old) == 1, "bonding_data"

new = '''_LITE_LOCK = threading.Lock()
_LITE = {"loop": None, "cli": None}


def _lite_reset():
    with _LITE_LOCK:
        loop, cli = _LITE.get("loop"), _LITE.get("cli")
        _LITE["loop"], _LITE["cli"] = None, None
    if loop and cli:
        try:
            asyncio.run_coroutine_threadsafe(cli.close(), loop).result(5)
        except Exception:
            pass
        try:
            loop.call_soon_threadsafe(loop.stop)
        except Exception:
            pass


def _lite():
    with _LITE_LOCK:
        if _LITE.get("cli") is not None:
            return _LITE["loop"], _LITE["cli"]
        from pytoniq import LiteClient
        loop = asyncio.new_event_loop()
        threading.Thread(target=loop.run_forever, daemon=True).start()
        cli = LiteClient.from_mainnet_config(trust_level=2, timeout=20)
        asyncio.run_coroutine_threadsafe(cli.connect(), loop).result(30)
        _LITE["loop"], _LITE["cli"] = loop, cli
        return loop, cli


def _nums(stack) -> list:
    out = []
    for it in stack or []:
        v = getattr(it, "value", None)
        if not isinstance(v, int):
            try:
                v = int(it)
            except Exception:
                v = 0
        out.append(int(v))
    return out


def run_get(addr: str, method: str, tries: int = 3):
    """get-метод через liteserver: (exit_code, stack). tonapi на этом геттере не работает."""
    from pytoniq_core import Address as PAddr
    last = None
    for i in range(tries):
        loop, cli = _lite()
        try:
            r = asyncio.run_coroutine_threadsafe(
                cli.run_get_method(PAddr(addr), method, []), loop).result(20)
            code = getattr(r, "exit_code", None)
            if code is None and isinstance(r, tuple):
                code, r = r[0], r[1]
            return int(code), r
        except Exception as e:
            last = e
            _lite_reset()
    raise SwapError("liteserver: %s" % last)


_BD = {}


def bonding_data(mint: str, ttl: float = 3.0) -> list:
    hit = _BD.get(mint)
    if hit and time.time() - hit[0] < ttl:
        return hit[1]
    code, stack = run_get(mint, "get_bonding_data")
    if code != 0:
        raise SwapError("get_bonding_data exit %d" % code)
    d = _nums(stack)
    if len(d) < 7:
        raise SwapError("get_bonding_data короткий: %d" % len(d))
    _BD[mint] = (time.time(), d)
    return d
'''

s = s.replace(old, new)
if "\nimport asyncio" not in s.split("\n")[0:12].__str__():
    pass
T.write_text(s, encoding="utf-8")
print("patched")
